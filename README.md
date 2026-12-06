# Story Blog

#### Video Demo: [https://youtu.be/1ovtG6Vr0a4?si=mqL19KUe-f1TXfCi]

#### Description:

Story Blog is a personal storytelling website built with Python and Flask as my CS50 Final Project. The website provides a platform for sharing written stories, personal experiences, and fictional narratives. It combines a public-facing blog with an administrative dashboard that allows the site owner to manage published content without having to interact directly with the database.

The main idea behind the project was to build a functional and visually appealing blog where visitors can read stories while the administrator has complete control over the website's content.

### Features

**1. Public Website**

The public side of the website allows visitors to explore and read published stories.

- A homepage featuring an introduction and recently published stories.
- A stories page displaying all published stories.
- Individual story pages with their titles, content, publication dates, and featured images.
- Pagination to make browsing through multiple stories easier.
- An About page introducing the author.
- A custom 404 page for stories that cannot be found.

**2. Administrator Authentication**

The website includes an authentication system that protects the administrative section.

- Initial administrator registration.
- Administrator login and logout.
- Password hashing using Werkzeug's security utilities.
- Session-based authentication.
- Protected administrative routes.
- Administrator password change functionality.

Registration is restricted to the initial administrator account. Once an administrator exists, additional registration is disabled.

**3. Administrative Dashboard**

The dashboard provides an overview of the blog and its content.

- Displays the total number of published stories.
- Shows the number of stories published during the current month.
- Displays the latest published story.
- Provides a list of recently published stories.
- Includes shortcuts for managing existing content.

**4. Story Management**

The administrator can manage the blog's content through the dashboard.

- Create and publish new stories.
- Edit existing stories.
- Delete stories.
- Upload featured images.
- Replace existing story images when editing.
- Automatically generate URL-friendly slugs from story titles.
- Search stories by title.
- Navigate through stories using pagination.

Uploaded images are stored in the `static/uploads/` directory.

### Technologies Used

The project was built using the following technologies:

- **Python:** Main programming language used for the application logic.
- **Flask:** Web framework used to handle routes, requests, sessions, and page rendering.
- **SQLite:** Database used to store administrator accounts and stories.
- **CS50 SQL Library:** Used to interact with the SQLite database.
- **HTML5:** Used to structure the website's pages.
- **CSS3:** Used for the website's layouts, styling, responsive design, and themes.
- **JavaScript:** Used for interactive features such as theme switching, scroll animations, reading progress, and mobile navigation.
- **Bootstrap:** Used for responsive layout support and selected interface components.
- **Werkzeug:** Used for password hashing and secure filename handling.
- **Jinja2:** Used for dynamic HTML rendering through Flask templates.

### Project Structure

The project is organized into the following directories and files:

```text
story/
│
├── app.py
├── requirements.txt
├── schema.sql
├── README.md
│
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── admin_style.css
│   │
│   ├── js/
│   │   ├── script.js
│   │   └── admin_script.js
│   │
│   ├── images/
│   │   ├── favicon.ico
│   │   ├── logo.png
│   │   ├── storyteller.jpeg
│   │   └── zeus.png
│   │
│   └── uploads/
│
└── templates/
    ├── 404.html
    ├── about.html
    ├── admin_base.html
    ├── base.html
    ├── change_password.html
    ├── create_story.html
    ├── dashboard.html
    ├── edit_story.html
    ├── index.html
    ├── login.html
    ├── manage_stories.html
    ├── register.html
    ├── stories.html
    └── story.html
```

### Database Design

The application uses SQLite with two main tables.

**Admin Table**

Stores the administrator's account information, including their name, username, email address, hashed password, and account creation date.

**Stories Table**

Stores the blog's content. Each story contains an ID, author ID, title, unique slug, content, image filename, publication date, and last updated date.

The relationship between the two tables is established through the `author_id` foreign key in the stories table.

The database schema is defined in `schema.sql`. The application reads and executes the schema when it starts, creating the required tables if they do not already exist.

### Design and Implementation Decisions

One of the important decisions I made was to separate the public website from the administrative dashboard. This makes the application easier to navigate and allows both sections to have their own layouts and styling.

The public website uses a warm, minimal design with light and dark themes. The administrator dashboard uses a separate interface with a sidebar, statistics cards, tables, and forms.

I also implemented independent theme preferences for the public website and the administrator dashboard using the browser's local storage. This allows each section to remember its selected theme.

JavaScript's Intersection Observer API is used to reveal selected elements as visitors scroll through the website. A back-to-top button and a reading progress indicator were also added to improve the reading experience.

For the administrative interface, I implemented a responsive mobile sidebar that can be opened and closed using a menu button. It also closes when a visitor selects a navigation link, clicks outside the sidebar, or presses the Escape key.

For security, administrator passwords are hashed before being stored in the database. Protected routes use a login-required decorator to prevent unauthenticated visitors from accessing administrative functions.

### Installation and Setup

To run the project locally:

1. Clone the project repository or download its source code.
2. Open a terminal in the project directory.
3. Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Install the required dependencies:

```bash
pip install -r requirements.txt
```

5. Configure a secure Flask secret key in `app.py`. Do not share or commit your secret key.
6. Start the application:

```bash
python app.py
```

7. Open the address displayed in the terminal in your web browser.

On the first run, the application creates the SQLite database tables using `schema.sql`. Visit the registration page to create the initial administrator account. After registration, log in to access the dashboard and begin publishing stories.

### Conclusion

Building Story Blog gave me an opportunity to apply what I learned about Python, Flask, databases, authentication, HTML, CSS, and JavaScript in a complete web application.

Throughout the project, I worked on connecting the frontend to the backend, managing database records, implementing authentication, handling image uploads, and creating a responsive user interface.

The project represents my understanding of the concepts covered in CS50 and my continued interest in building practical software applications.
