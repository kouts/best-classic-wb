# BestClassicWB - Brainstorming Notes

**Date:** 16 November 2026\
**Status:** Brainstorming only --- no implementation decisions beyond
the explicitly agreed principles.

## 1. Purpose of this document

This document captures the ideas, requirements, constraints, and
proposals discussed while reconsidering the maintainability and future
development of BestClassicWB (BCWB).

The goal of this phase is to collect and organise ideas. We are not yet
designing the detailed architecture or committing to implementation
choices.

## 2. Core goals and pain points

The current project is difficult to maintain in several ways:

-   Everything is installed in one go rather than being managed as
    independently identifiable packages.
-   Finding and applying package updates requires too much manual
    research.
-   It is difficult to know exactly which files each application or
    package installs, and where those files end up.
-   GitHub/Git does not preserve all Amiga filesystem permissions and
    protection flags in a way that reliably survives the development and
    release workflow.
-   Testing and maintenance should be repeatable and operable by scripts
    and, where useful, AI agents.

The desired result is a system that is easier to maintain, update,
reproduce, inspect, and test.

## 3. Agreed principles and requirements

### 3.1 Modular package installation

Move away from treating the distribution as one indivisible
installation.

-   Retain the original archive files for individual software packages.
-   Install packages individually by extracting/copying their contents
    into their final Amiga filesystem locations.
-   Keep package-specific installation instructions and destination
    mappings.
-   Record each package's origin/source and version.
-   Make it possible to identify which installed files belong to which
    package.

### 3.2 Package update system from the beginning

The update infrastructure should be present in the initial architecture,
even though the initial package versions must remain exactly those used
by BCWB 2.1.12.

The system should eventually be able to:

-   Check upstream sources for newer versions.
-   Compare discovered versions with the versions recorded in the
    package catalogue.
-   Retrieve original archives.
-   Verify downloaded files, for example with checksums where available.
-   Prepare package updates and apply package-specific installation
    steps.
-   Validate and test proposed updates.

**Important distinction: update infrastructure is in scope from day one;
adopting newer package versions is not.**

### 3.3 Explicit update adoption

Agreed policy:

> Update discovery is automatic; update adoption is explicit.

Scripts and agents may discover updates, report them, download archives,
prepare proposals, and run tests. They must not silently change the
official BCWB package catalogue or release contents.

A human explicitly reviews and approves updates before they become part
of the official distribution.

### 3.4 Preserve Amiga filesystem metadata

The development and release workflow must preserve Amiga filesystem
attributes that GitHub/Git does not reliably represent, including:

-   Amiga protection bits and flags.
-   Executable and other relevant file attributes.
-   Any additional filesystem metadata required for correct behaviour.

The solution should survive cloning, local development, CI builds, and
release packaging while remaining straightforward for developers to
maintain.

### 3.5 Complete filesystem traceability

Agreed principle:

> Not everything needs to be a package, but everything should be
> accounted for.

Every file in the final BCWB installation should be traceable, even if
it is not an independently managed package.

For each installed file, the system should ideally identify:

-   Its origin.
-   Its owning package or project component.
-   Whether BCWB modifies it.
-   Its final installation destination.
-   Its required Amiga filesystem attributes.

Potential categories include:

-   Independently versioned software packages.
-   Project-managed components, such as BCWB scripts and configuration.
-   Shared assets.
-   Generated files.

A useful future validation rule would be to fail the build when it
encounters an unexplained file, rather than allowing undocumented files
to enter the distribution.

### 3.6 Agent-operable, but script-first

The system should be designed so that both people and agents can operate
it through predictable, documented commands.

However, routine maintenance should rely on deterministic scripts
wherever possible. AI agents should supplement those scripts, not be
required for basic functionality.

**Script-driven core capabilities may include:**

-   Reading package definitions.
-   Checking configured upstream sources.
-   Retrieving version information.
-   Comparing available and installed versions.
-   Downloading and verifying archives.
-   Producing update reports.
-   Preparing update candidates.
-   Building and validating the distribution.

**Potential agent-assisted capabilities:**

-   Investigating sources that scripts cannot interpret.
-   Analysing release notes.
-   Finding version information on less structured websites.
-   Detecting changes in archive structure.
-   Suggesting installation changes.
-   Investigating compatibility or test failures.
-   Preparing proposed changes for human review.

A weekly maintenance run is a useful example: scripts check all sources
they can handle reliably; an agent can help with exceptional or
ambiguous cases. The result could be a report or proposed GitHub pull
request.

### 3.7 Windows and WinUAE as the primary development environment

The existing Windows 10 PC should be treated as the initial base of
operations.

It already has:

-   The current BCWB development environment.
-   WinUAE installed.
-   ChatGPT Desktop installed.

The architecture should therefore consider:

-   Windows-first developer workflows.
-   Building and validating BCWB directly on Windows.
-   Local WinUAE integration.
-   Agent access to the repository, command line, build output, and
    emulator testing environment.
-   Reproducibility on another Windows machine in the future.
-   Avoiding mandatory Linux, WSL, or Docker dependencies unless
    justified.

WinUAE should ideally become part of the development and testing
toolchain, rather than remaining a manually operated, separate
application.

### 3.8 GitHub remains the project home

The project will continue to live on GitHub.

GitHub remains the source of truth for:

-   Source code.
-   Package definitions and metadata.
-   Installation instructions.
-   Build and validation tooling.
-   Change history and reviews.
-   CI/CD and releases through GitHub Actions.

### 3.9 JSON rather than YAML

The preference is to use JSON for package definitions and configuration.

Reasons discussed:

-   Native support in Node.js and TypeScript.
-   Predictable syntax.
-   Straightforward machine and agent processing.
-   Validation through JSON Schema.
-   Avoiding YAML-specific parsing quirks and ambiguity.

This is a stated preference for the future design.

### 3.10 Updating is the priority; uninstalling is secondary

The priority order is:

1.  Discover available updates.
2.  Retrieve and verify updated archives.
3.  Process and install updated packages.
4.  Validate the resulting filesystem.
5.  Test the installation.

Clean uninstallation could be supported if it follows naturally from
package ownership and installation manifests, but it should not
complicate the initial design.

### 3.11 No installation profiles for now

The initial target is one canonical BCWB distribution.

Selectable package profiles or multiple distribution variants are not in
the initial scope. They may be considered as a future enhancement.

## 4. Preserve BCWB 2.1.12 as the baseline

This is a central constraint.

> Reproduce the existing BCWB 2.1.12 installation before changing its
> contents or behaviour.

The initial objective is to modernise the project structure and
maintenance process without changing the Amiga experience.

Initially:

-   No new packages.
-   No package removals.
-   No version upgrades.
-   No intentional configuration changes.
-   No intentional changes to existing installer behaviour.
-   Preserve existing filesystem characteristics and relevant metadata.

The new architecture should describe and reproduce the existing BCWB
2.1.12 contents.

Two broad milestones follow:

1.  **Reconstruction:** Reproduce BCWB 2.1.12 using the new architecture
    and verify the result.
2.  **Evolution:** Once reconstruction is verified, consider package
    updates and other product improvements through the controlled update
    process.

A useful acceptance criterion is that the new build process can
reproduce the original installation faithfully before any package
updates are adopted.

## 5. BCWB customisation is part of the product

An important clarification: BCWB is not merely a bundle of Amiga
applications. Its customisation is a fundamental part of its identity
and was part of the project's original motivation.

Examples include:

### Application customisation

-   Applications such as Directory Opus (DOpus) are preconfigured.
-   Application preferences and settings are customised.
-   Menus, buttons, scripts, integrations, and other application
    resources may be customised.

### Workbench and icon customisation

-   Standard icons have been replaced with NewIcons.
-   Custom `.info` files are used.
-   Application and drawer icons are customised.
-   The visual appearance of Workbench is made consistent.
-   Other visual settings, such as fonts and palettes, may also be part
    of the BCWB experience.

### Proposed principle: preserve BCWB identity independently of upstream versions

The goal is not simply to install the latest version of every
application. It is to preserve the coherent, carefully customised
Workbench experience that makes BestClassicWB distinctive.

The package model should distinguish upstream software from
BCWB-specific customisations.

For example, when maintaining Directory Opus, it should be possible to
distinguish:

-   The upstream application and its version.
-   BCWB-specific application configuration.
-   BCWB icons and other visual assets.
-   Patches or modifications applied by BCWB.

Updating upstream software should not accidentally overwrite BCWB
customisations.

Similarly, the system should help identify which icons are upstream,
which are BCWB creations, and which replace icons belonging to
particular applications.

Customisations may need to be represented as explicit, independently
testable components rather than hidden modifications scattered
throughout the filesystem.

## 6. Proposals to explore

The following are proposals for later consideration, not final design
decisions.

### 6.1 Central package catalogue

Represent each independently maintained software package with a JSON
definition.

Possible metadata:

-   Package name and current version.
-   Upstream source and download location.
-   Archive filename and checksum.
-   Update discovery method.
-   Installation type and instructions.
-   Destination mappings.
-   Dependencies and conflicts.
-   BCWB-specific patches or customisations.
-   Compatibility and testing information.

An illustrative package definition might look like this:

``` json
{
  "name": "IconLib",
  "version": "46.4.582",
  "source": {
    "type": "url",
    "url": "https://example.com/iconlib.lha",
    "archive": "IconLib.lha",
    "checksum": "..."
  },
  "installation": {
    "type": "archive",
    "destination": "SYS:",
    "instructions": []
  }
}
```

This is only an example to communicate the concept, not a final schema.

### 6.2 Package ownership and installation manifest

Generate or maintain a manifest that records every file installed by the
build.

Potential information per file:

-   Final Amiga path.
-   Owning package or project component.
-   Source archive or source file.
-   Checksum.
-   Amiga protection bits and other required attributes.
-   Any transformations or modifications applied.

This should answer both:

-   What files does a given package install?
-   Which package or component installed a particular file?

The manifest could be generated during the build from package
definitions and actual installation operations.

### 6.3 Preserve original archives and track transformations

Keep original upstream archives as immutable inputs wherever possible.

A possible processing flow:

1.  Acquire the original archive.
2.  Verify its checksum.
3.  Extract it.
4.  Apply BCWB patches, configuration, or other transformations.
5.  Assemble files into the final Amiga filesystem layout.
6.  Apply and verify filesystem metadata.
7.  Generate installation inventory and validation results.

This would make it easier to compare upstream software with
BCWB-modified files and to update one package without manually
reconstructing the whole distribution.

Archive storage still needs investigation. Some packages may be
redistributable and suitable for GitHub; others may require external
storage or manual acquisition because of licensing or redistribution
restrictions.

### 6.4 Multiple update discovery strategies

Not all Amiga software has a modern release API. Package definitions may
need to support different update discovery mechanisms, such as:

-   Aminet package lookup and metadata.
-   Direct download URLs.
-   GitHub Releases.
-   Official maintainer websites.
-   Website or page version checking.
-   Manually configured version checks where reliable automation is
    unavailable.

Aminet is particularly worth investigating because many Amiga packages
are distributed there. The system should use structured metadata where
possible rather than relying on AI to interpret every source.

### 6.5 Package dependencies and file conflicts

Packages may depend on libraries or other software, share configuration
files, or install files into overlapping locations.

Potential capabilities:

-   Declare package dependencies.
-   Detect overlapping destinations.
-   Identify shared files.
-   Warn when an update may overwrite files owned or used by another
    component.
-   Track files with multiple contributors or owners where appropriate.

The model should not blindly assume that every file has exactly one
owner.

### 6.6 WinUAE-based testing

Explore making WinUAE a first-class part of the build and test workflow.

Potential test levels:

  -----------------------------------------------------------------------
  Test                                Purpose
  ----------------------------------- -----------------------------------
  Package validation                  Check definitions, archives, and
                                      required inputs

  Filesystem validation               Verify expected files and
                                      destinations

  Metadata validation                 Verify Amiga protection bits and
                                      other attributes

  Installation test                   Verify that the installer completes

  Boot test                           Verify that the resulting Workbench
                                      starts

  Regression test                     Check that existing BCWB behaviour
                                      remains intact
  -----------------------------------------------------------------------

An ambitious future capability would allow an agent or automated test
runner to launch WinUAE, boot a prepared installation, execute
predefined tests, and collect logs or screenshots.

The feasibility and practical limitations of controlling and inspecting
WinUAE automatically still need investigation.

### 6.7 Command-line interface

Consider a TypeScript/Node.js CLI that exposes documented, deterministic
operations to developers, CI, and agents.

Illustrative commands:

``` bash
bcwb packages list
bcwb packages show IconLib

bcwb packages check-updates
bcwb packages update-report

bcwb packages prepare-update IconLib

bcwb build
bcwb validate
bcwb test
bcwb test:emulator
```

The CLI should ideally provide both human-readable output and
machine-readable JSON output.

The principle is that humans, agents, and GitHub Actions should use the
same operations rather than having separate AI-only mechanisms.

### 6.8 Complete installation inventory and build comparison

Generate an inventory of the final Amiga filesystem for every build.

This could support comparisons between builds and answer:

-   Which files changed between two BCWB versions?
-   Which package or component caused a change?
-   Did an update remove an unexpected file?
-   Are there files not accounted for by any package or project
    component?
-   Are there package definitions whose files are no longer present?

It could also help discover undocumented files in the existing BCWB
2.1.12 installation.

### 6.9 Package compatibility history

Record which BCWB version a package update was tested against, which
tests passed, and whether manual adjustments were required.

This history could help future maintainers and agents understand
previous compatibility decisions rather than starting from scratch.

## 7. Suggested conceptual system boundaries

The discussion points toward three complementary systems:

1.  **Package management**
    -   Knows what is installed, where it comes from, where it goes, and
        how it can be updated.
2.  **Build and testing**
    -   Reproduces BCWB, assembles the Amiga filesystem, preserves
        metadata, validates the result, and tests it in WinUAE.
3.  **Agent operations**
    -   Uses the same documented tools to discover updates, investigate
        issues, prepare changes, and run tests.

The agent should operate the same tools as a human developer or CI
workflow. It should not require a separate AI-specific update mechanism.

## 8. Open questions for a later planning phase

These are deliberately unresolved:

-   What should the final JSON package schema look like?
-   How should original archives be stored, especially when
    redistribution is restricted?
-   Which Aminet metadata and download mechanisms can be used reliably?
-   How should package-specific installation instructions be
    represented?
-   How should BCWB customisations, patches, and upstream software be
    separated?
-   How should shared files and file conflicts be represented?
-   What is the best way to preserve Amiga protection bits and other
    filesystem metadata across Windows, GitHub, CI, and packaging?
-   How much of WinUAE can be automated and inspected reliably?
-   Which tests can run unattended, and which will require manual
    verification?
-   How should the existing BCWB 2.1.12 installation be inventoried to
    establish the baseline?

## 9. Current scope summary

### In scope for the initial modernisation

-   Reproduce BCWB 2.1.12 faithfully.
-   Introduce modular package definitions and installation.
-   Preserve original package archives where possible.
-   Build the update system, without adopting newer package versions.
-   Make update discovery script-driven.
-   Require explicit approval for update adoption.
-   Account for every file in the final installation.
-   Preserve Amiga filesystem metadata.
-   Track BCWB application and visual customisations.
-   Support Windows-first development and investigate WinUAE automation.
-   Keep GitHub as the project home.
-   Prefer JSON metadata.

### Not currently in scope

-   Adding new software packages.
-   Removing existing packages.
-   Upgrading package versions.
-   Changing the BCWB user experience or configuration intentionally.
-   Multiple selectable installation profiles.
-   Building a sophisticated uninstall system (unless it comes naturally
    from package ownership and manifests).

------------------------------------------------------------------------

**Working principle:** Modernise how BCWB is described, assembled,
maintained, and tested without changing what BCWB 2.1.12 actually is.
Once that baseline can be reproduced and verified, package evolution can
happen through an explicit, traceable, and testable update process.
