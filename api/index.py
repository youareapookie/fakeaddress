from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from smartfaker import Faker
import asyncio

# Initialize the FastAPI app
app = FastAPI(
    title="SmartFaker API",
    description="A simple API to generate realistic fake addresses for various countries.",
    version="1.0.0",
)

# Initialize the Faker instance
# This can be done at the global scope as it's thread-safe
# and will be reused across function invocations for better performance.
fake = Faker()

# Configure CORS (Cross-Origin Resource Sharing)
# This allows your frontend (even on a different domain) to communicate with this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

@app.get("/")
async def read_root():
    """
    Root endpoint to welcome users and provide basic API information.
    """
    return {
        "message": "Welcome to the Fake Address Generator API!",
        "documentation": "/docs",
        "endpoints": {
            "/api/countries": "Get a list of all supported countries.",
            "/api/address": "Generate a fake address. Requires 'country_code' and optional 'amount' query parameters."
        }
    }

@app.get("/api/countries")
async def get_countries():
    """
    Endpoint to retrieve the list of all available countries.
    The data is fetched directly from the smartfaker library.
    """
    try:
        countries_list = fake.countries()
        return JSONResponse(content=countries_list)
    except Exception as e:
        # Handle any unexpected errors during the library call
        raise HTTPException(
            status_code=500,
            detail=f"An internal error occurred: {str(e)}"
        )

@app.get("/api/address")
async def get_fake_address(
    country_code: str = Query(..., description="The 2-letter country code (e.g., US, BD, GB)."),
    amount: int = Query(1, ge=1, le=100, description="The number of addresses to generate (min: 1, max: 100).")
):
    """
    Generates one or more fake addresses for a specified country.
    """
    # The smartfaker library uses 'GB' for the United Kingdom.
    # This is a common mapping to handle user input of 'UK'.
    if country_code.upper() == "UK":
        country_code = "GB"

    try:
        # Asynchronously call the smartfaker library to generate the address(es)
        addresses = await fake.address(country_code.upper(), amount)
        return JSONResponse(content=addresses)
    except ValueError as e:
        # This error is raised by smartfaker for invalid country codes
        raise HTTPException(
            status_code=404,  # Not Found
            detail=str(e)
        )
    except Exception as e:
        # Catch any other unexpected errors
        raise HTTPException(
            status_code=500,  # Internal Server Error
            detail=f"An unexpected error occurred while generating the address: {str(e)}"
        )

# Note: When deploying to Vercel, Vercel's platform handles running the app.
# You don't need the `if __name__ == "__main__":` block for deployment,
# but it's useful for local testing.
