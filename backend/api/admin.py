# Import enhanced admin classes instead of basic ones
from .admin_enhanced import *

# Import custom admin configuration to hide Django default models
from .admin_customization import setup_custom_admin

# Apply custom admin setup
setup_custom_admin()
