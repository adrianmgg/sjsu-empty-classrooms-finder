{pkgs ? import <nixpkgs> {}}:
pkgs.mkShell {
  nativeBuildInputs = [
    pkgs.ty
    (pkgs.python313.withPackages (p: [p.beautifulsoup4 p.intervaltree]))
    pkgs.deno
    pkgs.curl
  ];
}
