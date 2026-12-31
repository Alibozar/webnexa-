# WEBNEXA Enterprise Skills Framework

Version: 2.1  
Status: 35 modules imported; CI validation enabled

This directory is the repository-owned entry point for the enterprise engineering skills framework. The source package contains 35 skill modules. The modules must be added as individual `skills/<slug>/SKILL.md` files before the framework can be considered fully integrated.

## Operating rules

1. Use `MASTER_SKILLS.md` to route a task to the smallest relevant skill set.
2. Read the selected skill instructions before making changes.
3. Separate repository-evidenced current state from target architecture and recommendations.
4. Treat production deployment, migrations, secrets, DNS, paid integrations, and destructive operations as permission-gated.
5. Record each engineering phase with evidence, tests, limitations, and remaining work.
6. Do not describe shared-process workers as independent microservices unless independent deployment, ownership, contracts, and operational boundaries are evidenced.

## Framework contents

- `MASTER_SKILLS.md`: routing and execution rules.
- `REPOSITORY_CAPABILITY_REGISTER.md`: evidence-based repository capability status.
- `skills/<slug>/SKILL.md`: 35 individual skill modules.
- `templates/`: ADR, phase report, and acceptance-criteria templates are defined in the distributable package.

## Integration status

All 35 skill module paths have been imported into the repository. The CI validator enforces module count, frontmatter names, directory/name consistency, unique names, and required sections. Individual module content is a repository-maintained operational version aligned to the 2.1 framework; it is not byte-for-byte verified against the ZIP archive.
