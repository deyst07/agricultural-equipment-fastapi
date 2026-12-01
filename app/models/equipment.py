class Equipment:
    def __init__(self, equipment_id: int, name: str, quantity: int, type: str):
        self.equipment_id = equipment_id
        self.name = name
        self.quantity = quantity
        self.type = type

    def get_id(self):
        return self.equipment_id

sample_data = [
    Equipment(1, "трактор", 100, "машина"),
    Equipment(2, "косилка", 22, "обородувание"),
    Equipment(3, "комбаин", 333, "машина"),
]