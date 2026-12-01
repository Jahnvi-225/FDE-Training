import utils.net
import utils.clients
import utils.http_session
import utils.transport
import utils.session
from src.main import app, start


def main() -> None:
    """Run the FastAPI application with uvicorn."""
    start()
