def get_equipment_by_id(data, equipment_id: int):
    for x in data:
        if x.get_id() == equipment_id:
            return x