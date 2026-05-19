"""
Pydantic v2 Practice Exercises
Run: python pydantic_exercises.py
"""

from dataclasses import dataclass
from typing import Generic, Optional, TypeVar
from pydantic import BaseModel, Field, field_validator
from pydantic import ValidationError


# ─────────────────────────────────────────────
# Supporting models (from the refresher)
# ─────────────────────────────────────────────

class User(BaseModel):
    name: str
    age: int
    email: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name cannot be empty")
        return v.title()

    @field_validator("age")
    @classmethod
    def age_must_be_adult(cls, v: int) -> int:
        if v < 18:
            raise ValueError("must be 18+")
        return v


# ─────────────────────────────────────────────
# Exercise 1: BankAccount dataclass
# ─────────────────────────────────────────────
# TODO: Create a BankAccount dataclass with:
#   - owner: str
#   - balance: float = 0.0
#   - method deposit(amount: float) -> None  that adds to balance
#   - method withdraw(amount: float) -> None that subtracts (raise ValueError if overdraft)

@dataclass
class BankAccount:
    owner: str
    balance: float 

    def deposit(self, amount: float) -> None:
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError(f"Insufficient funds: balance is {self.balance}")
        self.balance -= amount


# ─────────────────────────────────────────────
# Exercise 2: parse_users — safe batch parsing
# ─────────────────────────────────────────────
# TODO: Write parse_users(data: list[dict]) -> list[User]
#   - Uses the User model above
#   - Skips (does not crash on) invalid entries
#   - Hint: catch pydantic.ValidationError

# YOUR CODE HERE


# ─────────────────────────────────────────────
# Exercise 3: Generic APIResponse model
# ─────────────────────────────────────────────
# TODO: Build a Pydantic model APIResponse[T] where:
#   - data: T
#   - success: bool = True
#   - message: str = ""
#   So that APIResponse[list[User]] and APIResponse[User] both work

# YOUR CODE HERE


# ─────────────────────────────────────────────
# Tests — uncomment as you complete each exercise
# ─────────────────────────────────────────────

def test_exercise_1():
    acc = BankAccount(owner="Alice", balance=0.00)
    acc.deposit(100.0)
    acc.deposit(50.0)
    assert acc.balance == 150.0, f"Expected 150.0, got {acc.balance}"

    acc.withdraw(30.0)
    assert acc.balance == 120.0, f"Expected 120.0, got {acc.balance}"

    try:
        acc.withdraw(999.0)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass  # expected

    print('Balance', acc.balance)
    print('Owner', acc.owner)
    print("Exercise 1 PASSED")


def parse_users(data: list[dict]) -> list[User]:
    result = []
    for item in data:
        try:
            result.append(User.model_validate(item))
        except ValidationError:
            pass  # skip invalid entries
    return result

def test_exercise_2():
    raw = [
        {"name": "Alice", "age": 30, "email": "alice@example.com"},  # valid
        {"name": "", "age": 25, "email": "x@y.com"},                  # invalid: empty name
        {"name": "Bob", "age": 15, "email": "bob@example.com"},       # invalid: under 18
        {"name": "Carol", "age": 22, "email": "carol@example.com"},   # valid
    ]
    users = parse_users(raw)
    print('Users', users)
    assert len(users) == 2, f"Expected 2 valid users, got {len(users)}"
    assert users[0].name == "Alice"
    assert users[1].name == "Carol"
    print("Exercise 2 PASSED")


def test_exercise_3():
    # Wrap a single user
    u = User(name="Alice", age=30, email="alice@example.com")
    resp = APIResponse[User](data=u)
    assert resp.success is True
    assert resp.data.name == "Alice"

    # Wrap a list of users
    users = [u, User(name="Bob", age=25, email="bob@example.com")]
    list_resp = APIResponse[list[User]](data=users, message="fetched 2 users")
    assert len(list_resp.data) == 2
    assert list_resp.message == "fetched 2 users"

    print("Exercise 3 PASSED")


if __name__ == "__main__":
    # Uncomment each test as you finish the exercise
    # test_exercise_1()
    # test_exercise_2()
    test_exercise_3()
