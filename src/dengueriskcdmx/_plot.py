def _plt():
    try:
        import matplotlib.pyplot as plt
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "Plotting requires matplotlib: pip install 'dengueriskcdmx[plot]'"
        ) from e
    return plt
