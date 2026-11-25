# Python 3.14 compatibility patch for Django 5.1 template context copying
# In Python 3.14, copy(super()) copies the super object rather than the instance.
import sys

if sys.version_info >= (3, 14):
    try:
        import django.template.context as _ctx

        def _python314_basecontext_copy(self):
            cls = self.__class__
            duplicate = cls.__new__(cls)
            duplicate.__dict__.update(self.__dict__)
            duplicate.dicts = self.dicts[:]
            return duplicate

        _ctx.BaseContext.__copy__ = _python314_basecontext_copy
    except ImportError:
        pass
