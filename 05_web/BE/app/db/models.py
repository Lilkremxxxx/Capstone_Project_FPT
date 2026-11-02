from app.modules.admin import models as admin_models
from app.modules.auth import models as auth_models
from app.modules.market import models as market_models
from app.modules.mlops import models as mlops_models
from app.modules.notifications import models as notification_models
from app.modules.users import models as user_models


def import_models() -> None:
    _ = (admin_models, auth_models, market_models, mlops_models, notification_models, user_models)
