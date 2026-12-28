from pydantic import BaseModel, EmailStr, Field


class OtpVerify(BaseModel):
    email: EmailStr

    code: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
    )


class OtpMessage(BaseModel):
    message: str