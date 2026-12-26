"""The messages of Shiplico. Each receiver gets the message in the argument ``event``."""

from django.dispatch import Signal

webhook_received = Signal()
"""Any message, also of a type that this package does not know yet."""

label_created = Signal()
label_refused = Signal()
label_cancelled = Signal()
return_created = Signal()
batch_completed = Signal()
delivery_modes_updated = Signal()

BY_TYPE = {
    "label.created": label_created,
    "label.refused": label_refused,
    "label.cancelled": label_cancelled,
    "return.created": return_created,
    "batch.completed": batch_completed,
    "delivery_modes.updated": delivery_modes_updated,
}
