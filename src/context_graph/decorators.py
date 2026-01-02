"""Decorator for automatic decision logging."""

import functools
import inspect
import json
import warnings
from typing import TYPE_CHECKING, Any, Callable, Optional

if TYPE_CHECKING:
    from .client import AsyncContextGraph, ContextGraph


def create_decision_decorator(
    client: "ContextGraph | AsyncContextGraph",
    agent_id: str,
    capture_args: bool = True,
    capture_return: bool = True,
    is_async: bool = False,
) -> Callable:
    """Create a decision logging decorator.

    This decorator wraps a function to automatically log decisions
    to the Context Graph API.

    The decorator captures:
    - Function name as part of action_taken
    - Function arguments as context_snapshot (if capture_args=True)
    - Return value as outcome (if capture_return=True)
    - Confidence is set to 1.0 (can be overridden in return value)

    The decorated function can return:
    - Any value: Will be serialized as outcome
    - A dict with special keys: {"__confidence": 0.8, "__action": "custom action", ...}
      These special keys are extracted and not included in outcome
    """

    def decorator(func: Callable) -> Callable:
        if is_async or inspect.iscoroutinefunction(func):

            @functools.wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                # Capture context from arguments
                context_snapshot = {}
                if capture_args:
                    sig = inspect.signature(func)
                    bound = sig.bind(*args, **kwargs)
                    bound.apply_defaults()
                    context_snapshot = _serialize_args(dict(bound.arguments))

                # Execute the function
                result = await func(*args, **kwargs)

                # Extract special keys from result
                confidence = 1.0
                action_taken = f"{func.__name__}()"
                outcome = None

                if isinstance(result, dict):
                    # Make a copy to avoid mutating original
                    result_copy = result.copy()
                    confidence = result_copy.pop("__confidence", 1.0)
                    action_taken = result_copy.pop("__action", action_taken)
                    if capture_return and result_copy:
                        outcome = json.dumps(result_copy)
                elif capture_return and result is not None:
                    outcome = (
                        json.dumps(result)
                        if not isinstance(result, str)
                        else result
                    )

                # Log the decision
                try:
                    await client.decisions.create(
                        agent_id=agent_id,
                        action_taken=action_taken,
                        confidence=confidence,
                        context_snapshot=context_snapshot,
                        outcome=outcome,
                    )
                except Exception as e:
                    # Don't fail the function if logging fails
                    warnings.warn(f"Failed to log decision: {e}")

                return result

            return async_wrapper
        else:

            @functools.wraps(func)
            def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
                # Capture context from arguments
                context_snapshot = {}
                if capture_args:
                    sig = inspect.signature(func)
                    bound = sig.bind(*args, **kwargs)
                    bound.apply_defaults()
                    context_snapshot = _serialize_args(dict(bound.arguments))

                # Execute the function
                result = func(*args, **kwargs)

                # Extract special keys from result
                confidence = 1.0
                action_taken = f"{func.__name__}()"
                outcome = None

                if isinstance(result, dict):
                    # Make a copy to avoid mutating original
                    result_copy = result.copy()
                    confidence = result_copy.pop("__confidence", 1.0)
                    action_taken = result_copy.pop("__action", action_taken)
                    if capture_return and result_copy:
                        outcome = json.dumps(result_copy)
                elif capture_return and result is not None:
                    outcome = (
                        json.dumps(result)
                        if not isinstance(result, str)
                        else result
                    )

                # Log the decision
                try:
                    client.decisions.create(
                        agent_id=agent_id,
                        action_taken=action_taken,
                        confidence=confidence,
                        context_snapshot=context_snapshot,
                        outcome=outcome,
                    )
                except Exception as e:
                    # Don't fail the function if logging fails
                    warnings.warn(f"Failed to log decision: {e}")

                return result

            return sync_wrapper

    return decorator


def _serialize_args(args: dict) -> dict:
    """Serialize function arguments for JSON storage."""
    result = {}
    for key, value in args.items():
        # Skip self/cls for methods
        if key in ("self", "cls"):
            continue
        try:
            # Try JSON serialization to ensure it's storable
            json.dumps(value)
            result[key] = value
        except (TypeError, ValueError):
            # Fall back to string representation
            result[key] = str(value)
    return result
