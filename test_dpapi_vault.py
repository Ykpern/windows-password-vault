from dpapi_vault import protect, unprotect
import sys
if sys.platform == 'win32':
    token = protect('sample password')
    assert token != 'sample password' and unprotect(token) == 'sample password'
    print('DPAPI round trip passed')
else:
    print('DPAPI is Windows-only')
