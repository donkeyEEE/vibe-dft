"""Project-local native AO YAML exchange."""
import sys
from ao_lite.ontology import main

if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
