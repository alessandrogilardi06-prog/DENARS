# DENARS

#### Video Demo: (https://youtu.be/-dwG5IUzxj0)

## Presentation
My name is Alessandro Gilardi and this is my final project for CS50x, named **DENARS**. In Italian, "money" is *denaro*, so I changed the ending to make it sound more English-like.

## Description
The idea behind this project is to take a closer look at your inflows and outflows to keep track of your money: where you spend the most, where your money comes from, and roughly how much you might need next year to keep the same habits as the past one.

There are many programs like this, but most of them are slow and full of ads. DENARS is fast and lightweight. It remembers your data through a simple account system—no email needed, just a username and password. It also lets you delete either your entire account or only the data you uploaded.

## Project Structure
- `sample_data/`
  - `prova1.csv`
- `static/`
  - `style.css`
- `templates/`
  - `apology.html`
  - `del_memory.html`
  - `delete.html`
  - `index.html`
  - `layout.html`
  - `login.html`
  - `register.html`
  - `upload.html`
- `app.py`
- `database.py`
- `denars.db`
- `helpers.py`
- `parser.py`
- `README.md`
- `requirements.txt`

### `sample_data/`
This folder contains the sample CSV files I used to test the program. I used a bank-statement-like file similar to what we have in Italy, and I also tested an English-style format to understand the differences between the two.

### `static/`
This folder contains the CSS file (`style.css`) used to customize the look of the web application.

### `templates/`
- **`apology.html`**: Like in the last CS50x problem set, I used an apology page to let the user know when something went wrong. It displays an error message and an error code.
- **`del_memory.html`**: Created for users who want to delete their uploaded data without deleting their account. It shows 3 text inputs (username, password, and password confirmation) to make sure the user really wants to proceed. If something is wrong, it redirects to `apology.html`. On `POST`, an SQL query deletes the user's rows from `operations` using `session["user_id"]`.
- **`index.html`**: This is the main and largest HTML file, showing all the information about the user's money. It uses 4 Chart.js charts fed with data from `app.py`:
  1. **Charts**: 3 bar charts and 1 doughnut chart. The first displays daily inflows and outflows. The second shows transaction types (only inflows, all transactions, or only outflows) controlled by 3 buttons. The third and fourth show monthly outflows and inflows, and can be adjusted using 4 range inputs.
  2. **Buttons**: The buttons above the second chart let the user switch between inflow types, all types, or outflow types.
  3. **Range inputs**: The 4 `<input type="range">` controls let the user choose the first and last month displayed in the last two charts.
  4. **Script**: Contains the JavaScript logic for creating and dynamically updating the charts.
- **`layout.html`**: The base template that lets each page change only its title and main body. It includes a top navigation bar with the project title and links to all pages.
- **`login.html`**: Lets the user enter a username and password. `app.py` checks whether they are correct: if they match, the user is sent to `index.html`; otherwise, to `apology.html`.
- **`register.html`**: Asks the user to enter a username and type their password twice to avoid mistakes. After registering, the user is redirected to the login page.
- **`upload.html`**: Lets the user upload a CSV file and choose a language (`ita` or `eng`), so the program knows how to interpret the file's columns and formatting. After uploading, it redirects to `index.html` with the new data.

## Backend

### `app.py`
- **Imports**: All the libraries required to run the application.
- **Flask and DB setup**: The basic setup commands to start the app and initialize the database tables.
- **`/`**: The largest route in `app.py`. It runs the SQL queries to fetch the user's data from the database, builds the lists needed by `index.html`, and renders the page. If there is no data yet, it handles the empty state (or redirects to `/upload`).
- **`/login`**: Clears the current session and, on `POST`, verifies the username and password against the database using SQL queries.
- **`/logout`**: Simply clears the session to log the user out.
- **`/register`**: Takes the username, password, and confirmation from the form. After validation, it stores the new user in the `users` table with a hashed password.
- **`/delete`**: Takes the username and password from the form, checks them, and deletes the user from the `users` table. Thanks to `ON DELETE CASCADE`, all of that user's records in `operations` are deleted automatically as well.
- **`/upload`**: Accepts a CSV file via an `<input type="file">`. The file is checked and parsed in `parser.py`, then inserted into the `operations` table via SQL queries.
- **`/del_memory`**: Lets the user delete only their records from the `operations` table while keeping their account in `users`.

### `database.py`
- **`get_db_connection()`**: A short helper function to open the connection to the SQLite database.
- **`tables_db()`**: Creates the `users` and `operations` tables if they don't already exist, then commits and closes the connection.
- **`sql()`**: A wrapper function that lets me run SQL queries from anywhere in the app by handling the connection, execution, and return values.

### `denars.db`
The SQLite 3 database file containing the `users` and `operations` tables.

### `helpers.py`
- **`login_required()`**: Uses `@wraps` to protect routes in `app.py`, redirecting unauthenticated users to `/login`.
- **`apology()`**: Renders `apology.html` with an error message and status code.
- **`password_with_username()` and `password_with_id()`**: Two helper functions reused across `app.py` to check whether a given password matches the stored hash.

### `parser.py`
- **`csv_to_dict()`**: Converts the uploaded CSV file into a Python dictionary.
- **`dict_to_dict()`**: Converts that raw dictionary into a standardized one with consistent keys, making it easier to read regardless of the original column headers.
- **`normalize_import()`**: Converts amounts to English-style `float` format.
- **`normalize_date()`**: Converts different date formats into a single standard format.

### Other Files
- **`README.md`**: Documentation of the project, its folders, and its files.
- **`requirements.txt`**: Lists the Python libraries needed to run the project on another machine.

## Sources & Credits
- Notes from the CS50x lectures
- **Gemini** for helping me understand the theory behind concepts and debugging
- **Claude** for helping me with some commands

All the code in this project was written by hand by me; AI tools were only used for explanations, theory, and reference.