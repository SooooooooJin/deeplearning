import chemprop
import pkgutil
print(chemprop.__path__)
print([m.name for m in pkgutil.iter_modules(chemprop.__path__)])
