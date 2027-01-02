import shutil
import os


def rm_if_exists(path):
    if not os.path.exists(path):
        return
    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)


def main():
    targets = [
        "logs/session",
        "logs/backup",
        "logs/fail_backup",
        "allure-results",
        "allure-report",
        ".pytest_cache",
    ]
    for t in targets:
        rm_if_exists(t)
        print(f"清理完成：{t}")


if __name__ == "__main__":
    main()
