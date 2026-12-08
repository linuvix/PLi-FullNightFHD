# PLi-FullNightFHD

Full HD Enigma2 skin for OpenPLi-based receivers.

## Runtime compatibility

The skin is declarative XML and image assets; it does not ship Python modules.
The target image's Enigma2 process and its Python runtime provide the execution
environment. The project validation workflow uses Python **3.14.10** to parse
all skin XML files and check screen declarations and include targets.

Passing this check confirms XML well-formedness only. It does not emulate the
Enigma2 skin renderer or prove that every optional plugin screen is available.
Always test the skin on the target OpenPLi image before deploying it.

## Local validation

From the repository root:

```sh
python3.14 tools/validate_skin.py
```

To make unresolved skin-local image references fail validation as well:

```sh
python3.14 tools/validate_skin.py --strict-assets
```
