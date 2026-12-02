# AN-T-4189 Model predecessor compatibility

The Local Release predecessor is the immutable previous ready image.
Version `0.4.4.78` identifies more than one image. The rows below use the
released source and the image recorded by each Task receipt.

| Receipt | Released source commit | Image ID (SHA-256) | Comparison path |
| --- | --- | --- | --- |
| AN-T-4186 | `fa1ce3f3d1eda67ffe7ba81ff9a992d1195af6f2` | `9159908071796d59c1afa19bd8eebfad5eda3f610bbf84f39f604500a4215059` | Mounted selector |
| AN-T-4185 | `504bc36d7e50b3f2abd9f498a9b15fe08dff9cf9` | `62311aa1b3c628463a4ba4d587f88df493b22a4a3e61b7b363348f6fc23b17a5` | Mounted selector |
| AN-T-4184 | `0bddaa2118d7147878d73587d616784b537bf852` | `bc7ba42a3dba93948e51f217a257553cc2eb5a4dc4c8ba552a075f0adadbc7bb` | Mounted selector |
| AN-T-4183 | `15c0bde1eadd0df76d251bae51816dfb15554107` | `70471f91a3704e5c385aa45e85937d9849def39e3a31ccf782e5d1b53c73ced2` | Mounted selector |
| AN-T-4200 | `2d4be6434cd9b9c420751f8a3c7b780f78d47ea7` | `b1c56f1e72e46b63427bcfdcbf56a57c6e0d9fa6975ce2c516c33ee4fd304aa3` | Mounted selector |
| AN-T-4182 | `18091397949e8fc55900518b7cacc44461fd919c` | `bbe40e7665f2f4c571cb7404dbd62b3e3baa0f791bb7f76afee3ef9d866ecdab` | Mounted selector |

The released registry, Tool API contract and Atom document implementation
have the same blobs across these six revisions. The checked blob IDs are
`0e4dce01f3f6f294b2ec28fd2fbfaa31ef94292d` for the registry,
`9e47c2ad35c8f83191e2dc096875194fa5f9907b` for the REST contract, and
`c2db246a57013327d65ffe4fffb0d351a89aff33` for the Atom document.
The REST contract uses GET and POST at `/`. MCP exposes the same
Workbench query and document tools.

- `query_schema` describes the public SQL tables. `query_run` can read Atom
  filenames. The examined public schema has no Model selection report
  that binds each selected Claim filename to the SHA-256 of its carrier.
- `iwe_console_atom_document` uses the carrier digest internally to verify
  its read. The reply exposes the document body and a filename that can be
  recomputed from the title. The body excludes the carrier Header. Its digest
  cannot establish the SHA-256 of the frozen carrier.
- The mounted selector parses the staged C9 carriers, derives the Claim
  subject and uses the predecessor's SQL path to select filenames. It then
  pairs those names with hashes of the same staged carrier bytes. The C59
  QueryStore and C67 beta SQL compatibility branches remain available.
- For other admitted predecessor IDs, use the mounted selector until a
  released public contract supplies equivalent evidence. Admission checks
  the immutable image ID, Linux OS and runtime schema label.

The control in `test_image_model_parity.py` exercises both selector
branches and verifies that the staging comparison rejects a different
filename or carrier hash. The candidate compiler and predecessor selector
share one staged source. The matrix records a source contract review.
Packaged predecessor verification requires AN2's release run.
