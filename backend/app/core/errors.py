from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.loans import UnknownLoanTypeError
from app.domain.simulator import SimulationError
from app.services.personas import PersonaNotFoundError


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(PersonaNotFoundError)
    def persona_not_found(_request: Request, exc: PersonaNotFoundError) -> JSONResponse:
        return _error(404, "persona_not_found", f"No persona '{exc}'")

    @app.exception_handler(SimulationError)
    def simulation_error(_request: Request, exc: SimulationError) -> JSONResponse:
        return _error(422, "invalid_simulation", str(exc))

    @app.exception_handler(UnknownLoanTypeError)
    def unknown_loan(_request: Request, exc: UnknownLoanTypeError) -> JSONResponse:
        return _error(422, "unknown_loan_type", f"Unknown loan type '{exc}'")
