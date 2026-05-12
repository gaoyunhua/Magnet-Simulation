import matplotlib.units as munits
import matplotlib.ticker as mticker

# Create a custom mT unit class
class mTUnit(munits.ConversionInterface):
    @staticmethod
    def convert(value, unit, axis):
        return value*1000  # Conversion logic here

    @staticmethod
    def axisinfo(unit, axis):
        return munits.AxisInfo(
            majloc=mticker.AutoLocator(),
            majfmt=mticker.ScalarFormatter(),
            label='mT'
        )

    @staticmethod
    def default_units(x, axis):
        return 'mT'

# Create a custom mm unit class
class mmUnit(munits.ConversionInterface):
    @staticmethod
    def convert(value, unit, axis):
        return value*1000  # Conversion logic here

    @staticmethod
    def axisinfo(unit, axis):
        return munits.AxisInfo(
            majloc=mticker.AutoLocator(),
            majfmt=mticker.ScalarFormatter(),
            label='mm'
        )

    @staticmethod
    def default_units(x, axis):
        return 'mm'

# Register the custom unit
