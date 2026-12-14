# Django Signals and Rectangle Assignment

This is a small Django project demonstrating three Django signal behaviors and
a custom iterable `Rectangle` class.

## Requirements

- Python 3.10+
- Django 5.0 or later (the project pins Django below 6.0)

## Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py test signals_demo
```

## Django Signals answers

### Q1. Synchronous or asynchronous by default?

Synchronous. The `post_save` receiver in `signals_demo/signals.py` is a normal
`def` function. The test saves a model and immediately checks that the receiver
has finished and written its log before `save()` returns.

Django 5.0+ also supports `async def` receivers, but ordinary synchronous
receivers are executed synchronously.

### Q2. Same thread as the caller?

For a synchronous receiver, yes. The test records `threading.get_ident()` in
the calling code and in the receiver, then asserts that the IDs are equal.
This proves the receiver ran in the caller's thread for this synchronous path.

### Q3. Same database transaction as the caller?

When the caller is inside `transaction.atomic()`, yes. The `post_save`
receiver writes a `SignalLog` row. The test then deliberately raises an
exception so the outer atomic block rolls back. It verifies that both the
original model row and the receiver's log row disappear.

Signals do not automatically create a transaction. If no outer transaction
exists, normal database autocommit behavior applies.

## Rectangle class

`signals_demo/rectangle.py` defines `Rectangle(length: int, width: int)`.
Its `__iter__` method yields the length dictionary first and the width
dictionary second.

Example:

```python
from signals_demo.rectangle import Rectangle

rectangle = Rectangle(10, 5)
print(list(rectangle))
# [{'length': 10}, {'width': 5}]
```

## Project structure

```text
django_signals_rectangle_assignment/
├── manage.py
├── requirements.txt
├── README.md
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── signals_demo/
    ├── __init__.py
    ├── apps.py
    ├── models.py
    ├── signals.py
    ├── rectangle.py
    └── tests.py
```
