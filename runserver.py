import argparse
import sys
import reg

def main():
    parser = argparse.ArgumentParser(description =
                                "The registrar application")
    parser.add_argument("port", type = int,
                    help ="the port at which the server should listen")
    port = parser.parse_args().port

    try:
        reg.app.run(host='0.0.0.0', port=port, debug=True)
    except Exception as ex:
        print(f"{sys.argv[0]}: {ex}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
