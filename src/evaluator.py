"""Модуль вычисления константных выражений в постфиксной форме."""

from typing import Any, Callable, Dict, List


MIN_ADD_OPERANDS = 2
MIN_UNARY_OPERANDS = 1
HEX_BASE = 16


class ConfigEvalError(Exception):
    """Исключение при семантической ошибке вычисления выражений."""


def parse_hex(token_str: str) -> int:
    """Преобразует строку шестнадцатеричного числа в целое."""
    return int(token_str, HEX_BASE)


def _op_add(stack: List[Any]) -> None:
    """Выполняет операцию сложения двух верхних элементов стека."""
    if len(stack) < MIN_ADD_OPERANDS:
        raise ConfigEvalError("Недостаточно операндов для сложения.")
    right = stack.pop()
    left = stack.pop()
    if not (isinstance(left, int) and isinstance(right, int)):
        raise ConfigEvalError("Сложение применимо только к числам.")
    stack.append(left + right)


def _func_sort(stack: List[Any]) -> None:
    """Сортирует массив на вершине стека."""
    if len(stack) < MIN_UNARY_OPERANDS:
        raise ConfigEvalError("Недостаточно операндов для sort().")
    target = stack.pop()
    if not isinstance(target, list):
        raise ConfigEvalError("Функция sort() применима только к массивам.")
    try:
        stack.append(sorted(target))
    except TypeError as exc:
        raise ConfigEvalError("Элементы массива несравнимы.") from exc


def _func_len(stack: List[Any]) -> None:
    """Вычисляет длину массива на вершине стека."""
    if len(stack) < MIN_UNARY_OPERANDS:
        raise ConfigEvalError("Недостаточно операндов для len().")
    target = stack.pop()
    if not isinstance(target, list):
        raise ConfigEvalError("Функция len() применима только к массивам.")
    stack.append(len(target))


OPERATIONS: Dict[str, Callable[[List[Any]], None]] = {
    "add": _op_add,
    "sort": _func_sort,
    "len": _func_len,
}


def evaluate_postfix(items: List[tuple], constants: Dict[str, Any]) -> Any:
    """Вычисляет постфиксное выражение на основе таблицы констант."""
    stack: List[Any] = []
    for kind, val in items:
        _process_item(kind, val, stack, constants)
    if len(stack) != MIN_UNARY_OPERANDS:
        raise ConfigEvalError("Некорректное константное выражение.")
    return stack[0]


def _process_item(
    kind: str, val: Any, stack: List[Any], constants: Dict[str, Any]
) -> None:
    """Обрабатывает один элемент постфиксного выражения."""
    if kind == "literal":
        stack.append(val)
    elif kind == "var":
        if val not in constants:
            raise ConfigEvalError(f"Неизвестная константа: {val}")
        stack.append(constants[val])
    elif kind in OPERATIONS:
        OPERATIONS[kind](stack)