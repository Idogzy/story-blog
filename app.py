# IMPORTS
# These libraries provide the tools needed to run the application.

import os
import re
from cs50 import SQL
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash
from math import ceil
from functools import wraps
from datetime import datetime


"""
    AI ASSISTANCE
    ChatGPT (OpenAI) provided guidance, explanations and debugging
    assistance during the development of this project.
    The application logic and implementation were primarily written
    by me, and suggestions were reviewed and adapted.
"""


# APPLICATION CONFIGURATION
# Create the Flask application.
app = Flask(__name__)

app.secret_key = "93242da7696c62615c7a079965932a2b1f1add00e23ceb117e7d5fd969839d38"

app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# These are the image formats that users are allowed to upload.
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


# GLOBAL TEMPLATE VARIABLES
# This function makes the current date and time available
# to all HTML templates without passing it separately to each route.
@app.context_processor
def inject_current_year():
    return {"now": datetime.now()}


# ERROR HANDLING
# Display our custom 404 page whenever a page cannot be found.
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


# HELPER FUNCTIONS

# Check whether an uploaded file has an allowed image extension.
def allowed_file(name):
    return name.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Convert a story title into a URL-friendly format.
def slugify(text):
    text = text.lower().strip()
    text = text.replace(" ", "-")
    return re.sub(r'[^a-zA-Z0-9-]', '', text)


# LOGIN PROTECTION
# This decorator prevents visitors who are not logged in
# from accessing protected admin pages.
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        # Check whether an admin ID exists in the session.
        if not session.get("id"):
            flash("You must be logged in to view this")
            return redirect(url_for("login"))

        # If the user is logged in, allow the original function to run.
        return func(*args, **kwargs)

    return wrapper


# DATABASE CONNECTION AND TABLE CREATION

# Connect the application to the SQLite database.
db = SQL("sqlite:///story.db")

# Open the SQL file that contains our database table definitions.
with open("schema.sql") as fn:
    f = fn.read()

# Split the SQL file into individual statements using semicolons.
# Execute each statement to make sure the required tables exist.
for c in f.split(";"):
    if c.strip() != "":
        db.execute(c)


# PUBLIC WEBSITE ROUTES

# HOME PAGE
# Display the four most recently published stories.
@app.route("/")
def index():

    stories = db.execute(
        """SELECT * FROM stories
        ORDER BY id DESC
        LIMIT 4
        """
    )

    # Send the stories to the homepage template.
    return render_template("index.html", stories=stories)


# SINGLE STORY PAGE
# Use the story slug from the URL to find and display a story.
@app.route("/story/<string:slug>")
def get_story_by_slug(slug):

    # Get the story and the name of the admin who published it.
    # The JOIN connects the stories table with the admin table.
    story = db.execute(
        """SELECT stories.*, admin.name AS author_name
        FROM stories
        JOIN admin ON stories.author_id = admin.id
        WHERE stories.slug = ?
        LIMIT 1
        """,
        slug
    )

    # If no story matches the supplied slug, show the 404 page.
    if not story:
        return render_template("404.html"), 404

    # Display the story using the story details returned by the database.
    return render_template("story.html", story=story[0])


# ALL STORIES PAGE
# Display all published stories with pagination.
@app.route("/stories")
def get_all_stories():

    # Get the requested page number from the URL.
    # If no page is provided, start from page 1.
    page_number = request.args.get("page", 1, type=int)

    # Count the total number of stories in the database.
    total_stories = db.execute("SELECT COUNT(*) FROM stories")[0]["COUNT(*)"]

    # Calculate the number of pages.
    # Each page displays six stories.
    total_pages = max(1, ceil(total_stories / 6))

    # Prevent the page number from going below 1.
    page_number = max(1, page_number)

    # Prevent users from requesting a page beyond the last page.
    page_number = min(page_number, total_pages)

    # Calculate how many stories should be skipped.
    # This tells the database where the requested page begins.
    offset = (page_number - 1) * 6

    # Get six stories for the selected page.
    stories = db.execute(
        "SELECT * FROM stories ORDER BY id DESC LIMIT 6 OFFSET ?",
        offset
    )

    # Pass the stories and pagination information to the template.
    return render_template(
        "stories.html",
        stories=stories,
        page_number=page_number,
        total_pages=total_pages
    )


# ABOUT PAGE
# Display information about the author.
@app.route("/about")
def about():
    return render_template("about.html")


# ADMIN REGISTRATION AND AUTHENTICATION

# ADMIN REGISTRATION
# Allow the first admin account to be created.
# Once an admin account exists, registration is disabled.
@app.route("/register", methods=["GET", "POST"])
def register():

    # Check how many admin accounts already exist.
    admin_count = db.execute("SELECT COUNT(*) FROM admin")[0]["COUNT(*)"]

    # Prevent anyone from creating another admin account.
    if admin_count > 0:
        return redirect(url_for("index"))

    # Display the registration form when the page is first opened.
    if request.method == "GET":
        return render_template("register.html")

    else:
        # Collect the information entered in the registration form.
        name = request.form.get("name")
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # Make sure all fields have been completed.
        if not name or not username or not email or not password or not confirmation:
            flash("All fields are required")
            return redirect(url_for("register"))

        # Check whether both password fields contain the same value.
        if password != confirmation:
            flash("Passwords do not match")
            return redirect(url_for("register"))

        # Hash the password before saving it to the database.
        # This means the original password is not stored as plain text.
        hashed_password = generate_password_hash(password)

        # Save the new admin account in the database.
        db.execute(
            "INSERT INTO admin (name, username, email, password) VALUES (?,?,?,?)",
            name, username, email, hashed_password
        )

        flash("Author registered successfully")
        return redirect(url_for("login"))


# ADMIN LOGIN
# Allow the admin to access the dashboard using their username and password.
@app.route("/login", methods=["GET", "POST"])
def login():

    # Display the login form when the page is first opened.
    if request.method == "GET":
        return render_template("login.html")

    else:
        # Collect the username and password submitted in the form.
        username = request.form.get('username')
        password = request.form.get('password')

        # Make sure both fields have been completed.
        if not username or not password:
            flash("Username and password are required")
            return redirect(url_for("login"))

        # Find the admin account matching the submitted username.
        admin = db.execute(
            "SELECT * FROM admin WHERE username = ? LIMIT 1",
            username
        )

        # If the username does not exist, reject the login attempt.
        if not admin:
            flash("Invalid username or password")
            return redirect(url_for("login"))

        # Compare the submitted password with the stored password hash.
        if not check_password_hash(admin[0]['password'], password):
            flash("Invalid username or password")
            return redirect(url_for("login"))

        # Store the admin's ID and name in the session.
        # Flask uses this information to recognise the logged-in admin.
        session["id"] = admin[0]["id"]
        session["name"] = admin[0]["name"]

        flash(f"Welcome {session['name'].capitalize()}, you have logged in successfully")
        return redirect(url_for("dashboard"))


# ADMIN LOGOUT
# Clear the current session and return the admin to the login page.
@app.route("/logout")
@login_required
def logout():

    # Remove the admin's session information.
    session.clear()

    flash("You have successfully logged out")
    return redirect(url_for("login"))


# ADMIN DASHBOARD
# Display an overview of the stories published on the website.
@app.route("/admin/dashboard")
@login_required
def dashboard():

    # Count all the stories currently stored in the database.
    total_stories = db.execute(
        "SELECT COUNT(*) FROM stories"
    )[0]["COUNT(*)"]

    # Count stories published during the current month.
    # SQLite's strftime function extracts the month and year
    # so they can be compared with the current date.
    current_month_stories = db.execute(
        """SELECT COUNT(*) FROM stories
        WHERE strftime('%m-%Y', created_at) = strftime('%m-%Y', 'now')
        """
    )[0]["COUNT(*)"]

    # Get the title and publication date of the latest story.
    recent_story = db.execute(
        "SELECT title, created_at FROM stories ORDER BY id DESC LIMIT 1"
    )

    # Get the five most recently published stories.
    recent_stories = db.execute(
        "SELECT id, title, slug, created_at FROM stories ORDER BY id DESC LIMIT 5"
    )

    # Send the dashboard information to the dashboard template.
    return render_template(
        "dashboard.html",
        total_stories=total_stories,
        current_month_stories=current_month_stories,
        recent_story=recent_story,
        recent_stories=recent_stories
    )


# STORY MANAGEMENT
# Display, search and paginate stories in the admin dashboard.
@app.route("/admin/stories")
@login_required
def manage_stories():

    # Get the requested page number from the URL.
    current_page = request.args.get("page", 1, type=int)

    # Make sure the page number is not less than 1.
    if current_page < 1:
        current_page = 1

    # Get the search term entered by the admin.
    search_query = request.args.get("q", "")

    # Set the number of stories to display on each page.
    per_page = 10

    # If a search term was provided, count only matching stories.
    if search_query:
        total_stories = db.execute(
            "SELECT COUNT(*) FROM stories WHERE title LIKE ?",
            "%" + search_query + "%"
        )[0]["COUNT(*)"]

    else:
        # Otherwise, count every story in the database.
        total_stories = db.execute(
            "SELECT COUNT(*) FROM stories"
        )[0]["COUNT(*)"]

    # Calculate the total number of pages.
    total_pages = max(1, ceil(total_stories / per_page))

    # Make sure the requested page does not exceed the last page.
    if current_page > total_pages:
        current_page = total_pages

    # Calculate where the selected page should start.
    offset = (current_page - 1) * per_page

    # If a search term exists, retrieve only matching stories.
    if search_query:
        stories = db.execute(
            "SELECT * FROM stories WHERE title LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?",
            "%" + search_query + "%", per_page, offset
        )

    else:
        # Otherwise, retrieve all stories for the selected page.
        stories = db.execute(
            "SELECT * FROM stories ORDER BY id DESC LIMIT ? OFFSET ?",
            per_page, offset
        )

    # Send the stories, search term and pagination details to the template.
    return render_template(
        "manage_stories.html",
        stories=stories,
        current_page=current_page,
        total_pages=total_pages,
        total_stories=total_stories,
        search_query=search_query
    )


# CHANGE ADMIN PASSWORD
# Allow a logged-in admin to update their password.
@app.route("/admin/change-password", methods=["GET", "POST"])
@login_required
def change_password():

    # Display the password change form.
    if request.method == "GET":
        return render_template("change_password.html")

    else:
        # Collect the password information submitted in the form.
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirmation = request.form.get('confirmation')

        # Make sure all password fields have been completed.
        if not current_password or not new_password or not confirmation:
            flash("All fields are required")
            return redirect(url_for("change_password"))

        # Find the currently logged-in admin using their session ID.
        admin = db.execute(
            "SELECT * FROM admin WHERE id = ? LIMIT 1",
            session["id"]
        )

        # Check whether the current password is correct.
        if not check_password_hash(admin[0]['password'], current_password):
            flash("Current password is incorrect")
            return redirect(url_for("change_password"))

        # Make sure the new password and confirmation match.
        if new_password != confirmation:
            flash("New passwords do not match")
            return redirect(url_for("change_password"))

        # Hash the new password before saving it.
        hashed_password = generate_password_hash(new_password)

        # Update the admin's password in the database.
        db.execute(
            "UPDATE admin SET password = ? WHERE id = ?",
            hashed_password, session["id"]
        )

        flash("Password updated successfully")
        return redirect(url_for("dashboard"))


# CREATE A STORY
# Allow the admin to publish a new story.
@app.route("/admin/stories/create", methods=["GET", "POST"])
@login_required
def create_story():

    # Display the story creation form.
    if request.method == "GET":
        return render_template("create_story.html")

    else:
        # Collect the story title, content and uploaded image.
        title = request.form.get("title")
        content = request.form.get("content")
        image = request.files.get("image")

        # Make sure the required fields and image have been provided.
        if not title or not content or not image or not image.filename:
            flash("Title, content and image are required")
            return redirect(url_for("create_story"))

        # Check whether the uploaded image has an allowed extension.
        if not allowed_file(image.filename):
            flash("Invalid image format")
            return redirect(url_for("create_story"))

        # Create a URL-friendly version of the story title.
        slug = slugify(title)

        # Check whether another story already uses the same slug.
        exist_slug = db.execute(
            "SELECT * FROM stories WHERE slug = ?",
            slug
        )

        # Prevent two stories from having the same URL.
        if exist_slug:
            flash("A story with this title already exists")
            return redirect(url_for("create_story"))

        # Clean the uploaded filename to make it safe to use.
        filename = secure_filename(image.filename)

        # Save the image inside the uploads folder.
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        # Save the new story and its image filename in the database.
        # The admin ID comes from the current session.
        db.execute(
            "INSERT INTO stories (author_id, title, slug, content, image) VALUES (?, ?, ?, ?, ?)",
            session["id"], title, slug, content, filename
        )

        flash("Story successfully created")
        return redirect(url_for("manage_stories"))


# EDIT AN EXISTING STORY
# Allow the admin to update a story that has already been published.
@app.route("/admin/stories/<int:story_id>/edit", methods=["GET", "POST"])
@login_required
def edit_story(story_id):

    # Find the story using its database ID.
    story = db.execute(
        "SELECT * FROM stories WHERE id = ?",
        story_id
    )

    # If the story does not exist, return to the story management page.
    if not story:
        flash("Story not found")
        return redirect(url_for("manage_stories"))

    # Get the first matching story from the database result.
    story = story[0]

    # Display the edit form with the current story information.
    if request.method == "GET":
        return render_template("edit_story.html", story=story)

    else:
        # Collect the updated title, content and optional image.
        title = request.form.get("title")
        content = request.form.get("content")
        image = request.files.get("image")

        # Make sure the title and content have been provided.
        if not title or not content:
            flash("Title and content are required")
            return redirect(url_for("edit_story", story_id=story_id))

        # Generate a new URL-friendly slug from the updated title.
        slug = slugify(title)

        # Check whether another story is already using this slug.
        # The current story is excluded from the search using its ID.
        exist_slug = db.execute(
            "SELECT * FROM stories WHERE slug = ? AND id != ?",
            slug, story_id
        )

        # Do not allow the updated story to use an existing slug.
        if exist_slug:
            flash("A story with this title already exists")
            return redirect(url_for("edit_story", story_id=story_id))

        # Keep the current image if the admin does not upload another one.
        filename = story['image']

        # If a new image was uploaded, check and save it.
        if image and image.filename:

            # Make sure the new image has an allowed extension.
            if not allowed_file(image.filename):
                flash("Invalid image format")
                return redirect(url_for("edit_story", story_id=story_id))

            # Clean the new filename and save the uploaded image.
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        # Update the story details in the database.
        # CURRENT_TIMESTAMP records when the story was last updated.
        db.execute(
            """UPDATE stories
            SET title = ?, slug = ?, content = ?, image = ?,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            title, slug, content, filename, story_id
        )

        flash("Story successfully updated")
        return redirect(url_for("manage_stories"))


# DELETE A STORY
# Allow the admin to remove a published story.
@app.route("/admin/stories/<int:story_id>/delete", methods=["POST"])
@login_required
def delete_story(story_id):

    # Find the story that the admin wants to delete.
    story = db.execute(
        "SELECT * FROM stories WHERE id = ?",
        story_id
    )

    # If the story does not exist, return to the management page.
    if not story:
        flash("Story not found")
        return redirect(url_for("manage_stories"))

    # Get the story details from the database result.
    story = story[0]

    # Check whether the story has an image saved.
    if story['image']:

        # Build the complete path to the image file.
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], story['image'])

        # Check that the image file exists before trying to delete it.
        if os.path.exists(image_path):
            os.remove(image_path)

    # Delete the story record from the database.
    db.execute("DELETE FROM stories WHERE id = ?", story_id)

    flash("Story deleted successfully")
    return redirect(url_for("manage_stories"))


# RUN THE APPLICATION
# This condition makes sure the development server starts
# only when this file is run directly.
if __name__ == "__main__":
    app.run(debug=True)
