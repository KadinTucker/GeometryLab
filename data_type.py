from enum import Enum

class DataType(Enum):
    TYPE_UNKNOWN = 0  # A 'null' type; only for error/trivial cases
    NOMINAL = 1  # Only equality is supported
    ORDINAL = 2  # Nominal; but where quality and comparisons supported (totally ordered domain)
    INTERVAL = 3  # Ordinal; and supports addition, multiplication, and subtraction.
    INTEGRAL = 4  # Integer-like: interval; and supports modulo and integer division (by integers).
    RATIO = 5  # Rational-like: interval; and supports arbitrary division, absolute value
    PERIODIC = 6  # Rational-like, but where x + T == x for some nonzero period T. Must be templated.
    TEXT = 7  # Arbitrary strings supported for e.g. remarks; discouraged in favour of nominal/ordinal with templates.

class DataTemplate:

    def __init__(self):
        self.DataType = DataType.TYPE_UNKNOWN

    def is_valid(self, value):
        """
        Returns whether the input value is a valid key for this data template
        """
        return True

    def portray(self, value):
        return value

    def is_eq(self, val1, val2):
        return val1 == val2

    def compare(self, val1, val2):
        return 0 if val1 == val2 else -1 if val1 < val2 else 1


class NominalTemplate(DataTemplate):

    """
    A nominal template can also act as an ordinal template
    where the key's value determines its order through the key order
    The key 0 is reserved for a default value
    """

    def __init__(self, template_name):
        super().__init__()
        self.DataType = DataType.NOMINAL
        # CONSIDER: using pandas dataframes for nominal class definitions.
        self.template_name = template_name
        self.keys: list[int] = [0]  # TODO: should be a search tree.
        self.names: dict[int, str] = {0: "N/A"}

    def add_key(self, key: int, name: str):
        self.keys.append(key)
        self.names[key] = name

    def change_key(self, old_key: int, new_key: int):
        # changes an existing key to a new value
        if new_key in self.keys:
            raise KeyError(f"key {new_key} already exists in template")
        for i in range(len(self.keys)):
            if old_key == self.keys[i]:
                self.keys[i] = new_key
                self.names[new_key] = self.names.pop(old_key)
                return
        raise KeyError(f"key '{old_key}' not in template")

    def portray(self, value):
        if value in self.keys:
            return self.names[value]
        else:
            raise KeyError(f"key '{value}' does not exist in template")

class TemplateGroup:

    def __init__(self, name, template_names):
        self.group_name = name
        self.template_names = template_names
        self.data_templates: list[DataTemplate] = []

    def add_template(self, to_add: DataTemplate, template_name: str):
        self.data_templates.append(to_add)
        self.template_names.append(template_name)

    def get_template_count(self):
        return len(self.data_templates)

