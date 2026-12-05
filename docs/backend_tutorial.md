# Simple backend requests

Start with requests that only receive and return data. Then use the same
methods to work with dummy rows in a separate database.

## Run the tutorial

From the `app/` directory:

```bash
docker compose up
```

Open <http://localhost:8000/docs> and expand **tutorial**. Choose an endpoint,
click **Try it out**, enter the values and click **Execute**. The tutorial routes
are part of the backend, so the same command starts them with the rest of the app.
Leave the terminal running, or use `docker compose up -d` for background mode.

## 1. Requests without a database

These examples echo your input. They do not save or update items. The GET item
example always returns a fixed name and price with the ID you requested.

| Method | Path | What to try |
|---|---|---|
| GET | `/tutorial?name=Anna` | A query parameter: `{"message": "Hello, Anna!"}` |
| GET | `/tutorial/items/7` | An integer path parameter |
| POST | `/tutorial/items` | A JSON body: `{"name": "Notebook", "price": 3.5}` |
| PUT | `/tutorial/items/7` | A complete replacement body; name and price are required |

`UPDATE` is the SQL command for changing a database row. In these HTTP examples,
use `PUT` to replace an item's name and price.

For example, in a second terminal:

```bash
curl 'http://localhost:8000/tutorial?name=Anna'

curl -X POST http://localhost:8000/tutorial/items \
  -H 'Content-Type: application/json' \
  -d '{"name": "Notebook", "price": 3.5}'
```

The Python examples are in `app/backend/routes/tutorial.py`, starting with
`say_hello`, `example_item`, `example_post` and `example_put`.

## 2. Items database

The `/tutorial/db/items` endpoints use a separate SQLite file named
`app/backend/tutorial.db`. The first database request creates the file and
its `tutorial_items` table automatically. No `.env` changes are needed.

The `tutorial_items` table has three columns:

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer | Generated primary key |
| `name` | String | Required item name, up to 100 characters |
| `price` | Float | Required item price |

`TutorialItem` in `app/backend/db/tutorial_database.py` defines this table.
`get_tutorial_db()` creates it if needed and supplies a session to each database
endpoint. The session closes after the request.

Try this sequence in `/docs`:

1. **GET** `/tutorial/db/items`: the new database returns `[]`.
2. **POST** `/tutorial/db/items` with `{"name": "Notebook", "price": 3.5}`:
   save a row and receive its generated `id` with status **201**.
3. **GET** `/tutorial/db/items/{item_id}` using that ID: read the saved row.
4. **PUT** the same URL with `{"name": "Pen", "price": 1.5}`: replace both fields.
5. **GET** the same URL again: see that the change was saved.
6. **DELETE** the same URL: remove the dummy row. A later GET returns **404**.

Missing items return **404**. Missing required fields, empty names and negative
prices return **422**. PUT requires both name and price.

Read `app/backend/db/tutorial_database.py` for the table and session setup, then
the second half of `app/backend/routes/tutorial.py` for the database requests.
The pattern is: open a session, read or change a row, commit writes, then close
the session. `refresh()` loads the saved values, including a newly generated ID.

Dummy items stay in the local SQLite file between runs and use separate tables
and sessions from the carousel database. In Docker, the file lives inside the
backend container and is reset when that container is recreated.
