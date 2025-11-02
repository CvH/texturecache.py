import texturecache
import sys
import io
from contextlib import redirect_stdout

class TextureCache:
    def __init__(self, argv=None):
        if argv is None:
            argv = []

        # Monkey patch sys.argv
        original_argv = sys.argv
        sys.argv = ['texturecache.py'] + argv

        try:
            texturecache.loadConfig(sys.argv[1:])
        finally:
            # Restore original sys.argv
            sys.argv = original_argv

        self.config = texturecache.gConfig
        self.logger = texturecache.gLogger
        self.totals = texturecache.TOTALS

    def _execute_command(self, command, *args):
        # Monkey patch sys.argv
        original_argv = sys.argv
        sys.argv = ['texturecache.py', command] + list(args)

        f = io.StringIO()
        with redirect_stdout(f):
            try:
                # The main function in texturecache handles the command execution
                texturecache.main(sys.argv[1:])
            except SystemExit as e:
                # The script calls sys.exit on completion. We'll ignore exit code 0.
                if e.code != 0:
                    # Potentially log this or handle it more gracefully
                    pass

        # Restore original sys.argv
        sys.argv = original_argv

        return f.getvalue()

    def search(self, query, validate_exists=False):
        command = 'S' if validate_exists else 's'
        return self._execute_command(command, query)

    def extract(self, sql_filter=None, validate_exists=False, delete_nonexistent=False, show_summary=False, summary_only=False):
        if delete_nonexistent:
            command = 'Xd'
        elif validate_exists:
            command = 'X'
        elif summary_only:
            command = 'F'
        elif show_summary:
            command = 'f'
        else:
            command = 'x'

        args = [sql_filter] if sql_filter else []
        return self._execute_command(command, *args)

    def delete(self, *ids):
        return self._execute_command('d', *[str(id) for id in ids])

    def cache(self, media_class, filter_str=None, force=False, dry_run=False, last_run=False):
        if force:
            command = 'C' if not last_run else 'lC'
        elif dry_run:
            command = 'nc' if not last_run else 'lnc'
        else:
            command = 'c' if not last_run else 'lc'

        args = [media_class]
        if filter_str:
            args.append(filter_str)
        return self._execute_command(command, *args)

    def prune(self, dry_run=True):
        command = 'p' if dry_run else 'P'
        return self._execute_command(command)

    def check_orphans(self, delete=False):
        command = 'R' if delete else 'r'
        return self._execute_command(command)

    def get_config(self):
        return self._execute_command('config')

    def get_version(self):
        return self._execute_command('version')

    def update(self, force=False):
        command = 'fupdate' if force else 'update'
        return self._execute_command(command)
