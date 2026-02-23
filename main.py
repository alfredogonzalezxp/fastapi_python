from fastapi import FastAPI

app = FastAPI()

def main():
    print("Starting FastAPI app...")
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

@app.get("/api/health")
def read_root():
    return {"Status": "Ok"}

@app.get("/api/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

if __name__ == "__main__":
    main()