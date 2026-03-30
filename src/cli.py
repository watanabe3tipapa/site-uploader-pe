import argparse
import sys

from uploader import Syncer


def main():
    parser = argparse.ArgumentParser(
        description="Site Uploader - Sync local files to GitHub and server"
    )
    parser.add_argument(
        "--config",
        "-c",
        default="config/config.yaml",
        help="Path to config file (default: config/config.yaml)",
    )
    parser.add_argument(
        "--message",
        "-m",
        default="Auto sync upload",
        help="Git commit message (default: 'Auto sync upload')",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()

    def progress_callback(message: str):
        if args.verbose:
            print(f"[INFO] {message}")
        else:
            print(f"  {message}")

    print(f"Starting sync with config: {args.config}")
    print()

    try:
        syncer = Syncer(config_path=args.config)
        result = syncer.sync(
            commit_message=args.message, progress_callback=progress_callback
        )

        print()
        if result["success"]:
            print("✓ Sync completed successfully!")
        else:
            print("✗ Sync completed with errors:")
            if result["git"]["error"]:
                print(f"  Git: {result['git']['error']}")
            if result["server"]["error"]:
                print(f"  Server: {result['server']['error']}")
            sys.exit(1)

        if args.verbose:
            print()
            print("Details:")
            print(f"  GitHub: {'Success' if result['git']['success'] else 'Failed'}")
            print(
                f"  Server: {result['server']['uploaded']} uploaded, {result['server']['skipped']} skipped"
            )

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
