import importlib
import importlib.util
import pkgutil


BASE_PACKAGE_CANDIDATES = ("", "Quant_Engine")


def _resolve_package(sub_package: str):
    for base_package in BASE_PACKAGE_CANDIDATES:
        full_package = f"{base_package}.{sub_package}" if base_package else sub_package
        try:
            if importlib.util.find_spec(full_package) is not None:
                return full_package
        except ModuleNotFoundError:
            continue
    raise ModuleNotFoundError(f"Could not resolve package '{sub_package}'")


def auto_import(sub_package: str):
    full_package = _resolve_package(sub_package)

    package = importlib.import_module(full_package)

    for _, module_name, _ in pkgutil.walk_packages(
        package.__path__,
        prefix=full_package + "."
    ):
        importlib.import_module(module_name)


def load_all():
    required = ["metrics", "portfolio"]
    optional = ["capital", "risk_control", "stress", "survival"]

    robustness_candidates = ("robustness", "roubustness")
    loaded_robustness = False

    for sub_package in required:
        auto_import(sub_package)

    for candidate in robustness_candidates:
        try:
            auto_import(candidate)
            loaded_robustness = True
            break
        except ModuleNotFoundError:
            continue

    if not loaded_robustness:
        raise ModuleNotFoundError(
            "Could not resolve robustness package "
            "(expected one of: robustness, roubustness)"
        )

    for sub_package in optional:
        try:
            auto_import(sub_package)
        except ModuleNotFoundError:
            continue
