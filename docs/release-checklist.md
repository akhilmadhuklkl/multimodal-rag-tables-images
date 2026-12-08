# Local release-readiness checklist

Use this checklist before sharing or demonstrating the project locally.

## Verification

- [ ] Run `./scripts/verify_project.ps1` from the repository root.
- [ ] Confirm the backend test suite passes.
- [ ] Confirm the frontend production build succeeds.
- [ ] Open the custom UI and verify the backend health indicator is connected.
- [ ] Upload a representative PDF and ask at least one table or chart question.

## Security and privacy

- [ ] Keep `.env` local and never commit API keys.
- [ ] Keep private PDFs outside Git history.
- [ ] Use `CORS_ORIGINS` to limit browser origins when needed.
- [ ] Review request IDs and logs before sharing screenshots or logs publicly.

## Storage-conscious operation

- [ ] Remove temporary `.pytest-tmp` files after verification when no longer needed.
- [ ] Use the archive and delete actions to manage old document files.
- [ ] Keep semantic embeddings disabled unless the local machine needs them.
- [ ] Remember that only local indexes and document artifacts consume disk space.

## Intentionally postponed

- Production deployment
- Authentication and multi-user access
- Hosted database or hosted vector store
- Large-scale embedding infrastructure
