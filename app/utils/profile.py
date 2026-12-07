from fastapi import Depends

def get_current_user():
    return {
        "email":"as@gmails.com",
        "password":"asim123"
    }

def get_active_user(user : dict = Depends(get_current_user)):
    return {**user, "active": True}