from fastapi import params

from api.deps import get_caller_context

segment = "v1"
dependencies: tuple[params.Depends, ...] = (params.Depends(get_caller_context),)
