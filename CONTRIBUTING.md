# Contributing

Thanks for helping. Contributions come in through pull requests from forks. Nobody but the owner pushes to this repo.

## Workflow
1. Fork the repo and create a branch in your fork.
2. Read [docs/plan.md](docs/plan.md) first. It is the single source of truth for rules, circuits, parts and decisions.
3. Keep each PR to one change and explain what it does and why.
4. Firmware changes: run `pio test -e native` in `firmware/` before opening the PR, and say in the PR what you tested on hardware, if anything.
5. Open the PR against `main` and tick the agreement box in the PR template.

## Ground rules
- **Safety:** never aim the laser at faces. Dim it with a resistor, never in firmware.
- **Privacy:** this repo is public. Leave out personal names, locations, emails, account links and local file paths, in files and in commits.
- Don't commit secrets, large binaries or throwaway scripts.

## License status
This project has **no open-source license**. All rights are reserved by the project owner. You may view it and fork it on GitHub to propose changes. Any other copying, reuse or distribution needs written permission.

## Contributor agreement
By opening a pull request, you agree to the following for everything you submit to this project (code, designs, documents and other material, together "your contribution"):

1. **Ownership.** You keep the copyright in your contribution.
2. **Copyright license.** You grant the project owner, and anyone the owner authorizes, a perpetual, worldwide, non-exclusive, royalty-free, irrevocable license to use, copy, modify, publish, distribute, sublicense and sell your contribution and works based on it, under any license terms the owner chooses, including commercial and closed-source terms.
3. **Patent license.** If you hold patent rights that your contribution infringes, you grant the same parties a perpetual, worldwide, royalty-free, irrevocable license under those rights to make, use, sell and import your contribution and the project as it includes it.
4. **Your right to submit.** The contribution is your own original work, or you have the right to submit it under these terms. If your employer or school has rights to your work, you have their permission.
5. **No obligation.** The owner doesn't have to accept, use or credit your contribution. You give it "as is", with no warranty.
6. **Confidential ideas.** Don't put anything you want to keep confidential or patent in a PR or issue, since this repo is public. Raise it privately with the owner first.
