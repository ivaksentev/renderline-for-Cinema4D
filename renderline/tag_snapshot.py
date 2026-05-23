"""Temporary tag override snapshot/restore helpers."""


class TagOverrideRecord(object):
    def __init__(self, obj, tag_type, tag, created, values):
        self.obj = obj
        self.tag_type = tag_type
        self.tag = tag
        self.created = created
        self.values = values


class TagOverrideSnapshot(object):
    def __init__(self):
        self.records = []

    def add(self, obj, tag_type, tag, created, values):
        self.records.append(TagOverrideRecord(obj, tag_type, tag, created, values))

    def restore(self):
        for record in reversed(self.records):
            if record.obj is None:
                continue
            if record.created:
                record.obj.KillTag(record.tag_type)
                continue
            if record.tag is None:
                continue
            values = record.values.items() if hasattr(record.values, "items") else record.values
            for param_id, value in values:
                record.tag[param_id] = value
        self.records = []
