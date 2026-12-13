import numpy as np

INCH2CM = 2.54

# Anything that can be divided by a float: a number or a numpy array.
Length = float | int | np.floating | np.integer | np.ndarray


def cm_to_inches(cm: Length) -> Length:
    """
    Convert a length from centimetres to inches.

    Parameters
    ----------
    cm : float, int or numpy.ndarray
        Length in cm.

    Returns
    -------
    float or numpy.ndarray
        Length in inches.
    """
    return cm / INCH2CM


def inches_to_cm(inches: Length) -> Length:
    """
    Convert a length from inches to centimetres.

    Parameters
    ----------
    inches : float, int or numpy.ndarray
        Length in inches.

    Returns
    -------
    float or numpy.ndarray
        Length in cm.
    """
    return inches * INCH2CM
