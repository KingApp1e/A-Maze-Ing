import sys
import typing


def main() -> None:
    if len(sys.argv) == 2:
        file: typing.IO[str] | None = None
        try:
            file = open(sys.argv[1])
            content = file.read()
            print(content)
        except (OSError, UnicodeDecodeError) as e:
            print (e)
        finally:
            if file is not None:
                file.close()
    else:
        print("You have to provide a file!")
        return


if __name__ == "__main__":
    main()
