"""English source messages map to Russian and Kazakh translations."""
from translations.common import MESSAGES as COMMON
from translations.tasks import MESSAGES as TASKS
from translations.goals import MESSAGES as GOALS
from translations.settings import MESSAGES as SETTINGS
from translations.feedback import MESSAGES as FEEDBACK

from translations.reports import MESSAGES as REPORTS

MESSAGES = {**COMMON, **TASKS, **GOALS, **SETTINGS, **FEEDBACK, **REPORTS}
