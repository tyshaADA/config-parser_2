"""Синтаксический анализатор и преобразователь AST в структуры Python."""

from typing import Any, Dict, List
from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError
import yaml

from src.evaluator import ConfigEvalError, evaluate_postfix, parse_hex
from src.grammar import GRAMMAR


EXPECTED_RESULT_COUNT = 1


class ConfigSyntaxError(Exception):
    """Исключение при синтаксической ошибке во входном тексте."""


class ConfigTransformer(Transformer):
    """Трансформер дерева разбора Lark в целевые значения."""

    def __init__(self) -> None:
        """Инициализирует хранилище констант."""
        super().__init__()
        self.constants: Dict[str, Any] = {}

    def number(self, items: List[Any]) -> int:
        """Преобразует токен числа в int."""
        return parse_hex(str(items[0]))

    def array(self, items: List[Any]) -> List[Any]:
        """Преобразует элементы массива в список Python."""
        return [item for item in items if item is not None]

    def const_decl(self, items: List[Any]) -> None:
        """Сохраняет объявленную константу в словарь."""
        name = str(items[0])
        self.constants[name] = items[1]
        return None

    def var_ref(self, items: List[Any]) -> tuple:
        """Создает кортеж ссылки на константу для постфиксного стека."""
        return ("var", str(items[0]))

    def op_add(self, _: List[Any]) -> tuple:
        """Создает кортеж операции сложения."""
        return ("add", None)

    def func_sort(self, _: List[Any]) -> tuple:
        """Создает кортеж функции сортировки."""
        return ("sort", None)

    def func_len(self, _: List[Any]) -> tuple:
        """Создает кортеж функции вычисления длины."""
        return ("len", None)

    def const_expr(self, items: List[Any]) -> Any:
        """Вычисляет константное выражение."""
        prepared = [
            item if isinstance(item, tuple) else ("literal", item)
            for item in items
        ]
        return evaluate_postfix(prepared, self.constants)

    def start(self, items: List[Any]) -> Any:
        """Возвращает итоговое вычисленное значение конфигурации."""
        values = [item for item in items if item is not None]
        if not values:
            return None
        return values[-EXPECTED_RESULT_COUNT]


def transpile_to_yaml(source_text: str) -> str:
    """Транслирует текст конфигурационного языка в формат YAML."""
    parser = Lark(GRAMMAR, parser="lalr")
    try:
        tree = parser.parse(source_text)
        transformer = ConfigTransformer()
        result = transformer.transform(tree)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(
            f"Синтаксическая ошибка в строке {exc.line}, "
            f"столбце {exc.column}."
        ) from exc
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigEvalError):
            raise ConfigSyntaxError(str(exc.orig_exc)) from exc
        raise
    return yaml.safe_dump(result, allow_unicode=True, sort_keys=False)