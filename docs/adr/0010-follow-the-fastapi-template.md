# Follow the FastAPI full-stack template's layout

The backend is organised like the backend of [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template/tree/master/backend), so anyone who knows FastAPI's own example can find their way around. It is more structure than three routes need, in exchange for a familiar place for each new piece.

## Consequences

- We leave out what we have no use for: database, migrations, login, email, Docker and scripts.
- `app/stations.py` takes the place of `crud.py`, because there is no database to read or write.
- The backend's import name is `app`. That is fine for an application, but it is not meant to be installed as a library.
