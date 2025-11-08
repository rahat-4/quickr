from typing import get_args
from types import UnionType


def parametrized(dec):
    def layer(*args, **kwargs):
        def repl(f):
            return dec(f, *args, **kwargs)

        return repl

    return layer


def get_type_name(typ):
    if isinstance(typ, UnionType):
        data_type = " | ".join(t.__name__ for t in get_args(typ))
    else:
        try:
            data_type = str(typ).split("'")[1]
        except:
            data_type = str(typ)
    dtype = data_type.replace(" ", "")

    return dtype


@parametrized
def config(func, inp_type=None, out_type=None):
    if func.__doc__ is None:
        raise AttributeError(f"The function '{func.__name__}' is missing a docstring.")

    conf = {
        "inp_type": get_type_name(inp_type),
        "out_type": get_type_name(out_type),
        "doc": " ".join([line.strip() for line in func.__doc__.split("\n")]),
        "name": func.__name__,
    }

    def wrapper(*args, **kwargs):
        returned_value = func(*args, conf=conf, **kwargs)
        return returned_value

    wrapper.conf = conf
    return wrapper