# benchtrash 1.76 (5 October 2014) → 1.80

Status: ready_for_review

## Candidate archives

- BenchTrash.lha from https://ftp.fau.de/aminet/util/wb/BenchTrash.lha. Locally pinned SHA-256 d94d771cb9ad6ebb3cfbee2acda69d0bb449b78e0ef5c864009480569205ce1b.

## Installed changes

- Changed Locale/Help/english/BenchTrash.guide (BenchTrash.guide → BenchTrash/BenchTrash.guide). Fields: bytes, sha256.
- Changed WBStartup/BenchTrash (BenchTrash → BenchTrash/BenchTrash). Fields: bytes, sha256.

1 installed package entries match the reference.

## dependencyChecks

~~~json
[
  {
    "path": "Classes/Gadgets/layout.gadget",
    "required": true,
    "status": "present"
  },
  {
    "path": "Classes/window.class",
    "required": true,
    "status": "present"
  }
]
~~~

## candidateNotes

~~~json
[
  "Select the ReAction build, corresponding to the installed BenchTrash binary. Keep the BCWB startup icon and its tooltypes.",
  "Update the English guide alongside the executable. The alternate GadTools build, publisher installer, language extras and helper tools remain outside this mapping.",
  "Aminet and the embedded executable both report 1.80. The staged archive hash was calculated locally."
]
~~~

See proposal.json for exact hashes, protection bits, and comments.
