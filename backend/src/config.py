from typing import Annotated
from pydantic_settings import BaseSettings
from pydantic import Field

class ConfigurationVariables(BaseSettings):
    database_url: Annotated[str, Field(alias="POSTGRES_URL")]
    log_sql_queries: Annotated[bool, Field(alias="LOG_SQL_QUERIES", default=False)]

configuration_variables = ConfigurationVariables()
