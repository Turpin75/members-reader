"""Allow ``python -m members_reader``."""

import sys

from .cli import main

sys.exit(main())
