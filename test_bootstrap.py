from domainhunter.bootstrap import lookup

for tld in [
    "com",
    "net",
    "org",
    "app",
    "dev",
    "io",
    "es",
]:
    print(f"{tld:5} -> {lookup(tld)}")
