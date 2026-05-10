from sample_app.cli import main

# Keep python -m sample_app as a tiny handoff to the real CLI module. This file
# should stay free of application logic so the command-line behavior is testable
# through sample_app.cli.main().
if __name__ == "__main__":
    raise SystemExit(main())
