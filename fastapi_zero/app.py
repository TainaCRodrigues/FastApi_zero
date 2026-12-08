from fastapi import FastAPI

from fastapi_zero.routers import auth, todo, users

app = FastAPI()

app.include_router(auth.app)
app.include_router(users.app)
app.include_router(todo.app)


@app.get('/', status_code=200)
def read_root():
    return {'message': 'Ola mundo'}
