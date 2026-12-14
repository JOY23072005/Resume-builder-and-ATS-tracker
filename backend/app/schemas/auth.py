"""Request models for the auth endpoints."""

from pydantic import BaseModel, ConfigDict, Field


class SignupRequest(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    password: str = Field(min_length=1)


class LoginRequest(BaseModel):
    email: str = Field(min_length=1)
    password: str = Field(min_length=1)


class EmailRequest(BaseModel):
    email: str = Field(min_length=1)


class VerifyEmailRequest(BaseModel):
    email: str = Field(min_length=1)
    otp: str = Field(min_length=1)


class ResetPasswordRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    email: str = Field(min_length=1)
    otp: str = Field(min_length=1)
    new_password: str = Field(min_length=1, alias="newPassword")


class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=1)
