from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from tor_d1.assay.interpolation import PCHIP
from tor_d1.properties import correlations as corr
from tor_d1.properties.commercial_fluids import REFERENCE_TEMPERATURE_C, load_commercial_fluids
from tor_d1.properties.cut_model import CutPropertyModel


