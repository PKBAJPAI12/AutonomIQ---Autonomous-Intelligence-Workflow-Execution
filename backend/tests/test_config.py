
from backend.app.core.config import settings


def test_application_configuration():
    assert settings.APP_NAME == "AutonomIQ"
    assert settings.APP_VERSION == "0.1.0"
    assert settings.ENVIRONMENT == "development"
    assert settings.LOG_LEVEL == "INFO"