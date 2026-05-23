"""Data models for Renderline."""


class ProductItem(object):
    def __init__(self, obj, display_name, slug, index, is_valid=True, warning=""):
        self.obj = obj
        self.display_name = display_name
        self.slug = slug
        self.index = index
        self.is_valid = is_valid
        self.warning = warning


class CameraItem(object):
    def __init__(self, obj, display_name, slug, index, is_valid=True, warning=""):
        self.obj = obj
        self.display_name = display_name
        self.slug = slug
        self.index = index
        self.is_valid = is_valid
        self.warning = warning


class RenderJob(object):
    def __init__(self, product, camera, output_path, index, pass_type="product"):
        self.product = product
        self.camera = camera
        self.output_path = output_path
        self.index = index
        self.pass_type = pass_type
        self.status = "pending"
        self.result = None
        self.error = ""

    def get_label(self):
        if self.pass_type == "environment":
            return "Environment / %s" % (self.camera.display_name or "<unnamed>")
        if self.pass_type == "beauty":
            return "Beauty / %s / %s" % (
                self.product.display_name or "<unnamed>",
                self.camera.display_name or "<unnamed>",
            )
        product_name = self.product.display_name if self.product is not None else "<none>"
        return "Product + Shadow / %s / %s" % (product_name or "<unnamed>", self.camera.display_name or "<unnamed>")


class ScanResult(object):
    def __init__(self, products=None, cameras=None, warnings=None):
        self.products = products or []
        self.cameras = cameras or []
        self.warnings = warnings or []

    @property
    def is_valid(self):
        return bool(self.products) and bool(self.cameras)


class BatchStats(object):
    def __init__(self):
        self.total = 0
        self.done = 0
        self.failed = 0
        self.skipped = 0
        self.stopped = False
