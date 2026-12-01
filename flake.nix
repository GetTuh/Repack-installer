{
  description = "GTK installer for Windows games using UMU and Proton";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      python = pkgs.python3.withPackages (ps: [ ps.pygobject3 ]);
      gtkLibraries = with pkgs; [
        gtk4
        libadwaita
      ];
      umu = pkgs.lib.getExe pkgs.umu-launcher;
    in
    {
      packages.${system}.default = pkgs.stdenvNoCC.mkDerivation {
        pname = "repack-installer";
        version = "dev";
        src = ./.;
        dontBuild = true;

        nativeBuildInputs = with pkgs; [
          gobject-introspection
          wrapGAppsHook4
        ];
        buildInputs = gtkLibraries ++ [ python ];

        installPhase = ''
          runHook preInstall
          install -Dm755 repack_installer.py "$out/bin/repack-installer"
          install -Dm644 host_process.py "$out/bin/host_process.py"
          install -Dm644 portable_umu.py "$out/bin/portable_umu.py"
          patchShebangs --host "$out/bin/repack-installer"
          install -Dm644 io.github.GetTuh.RepackInstaller.desktop \
            "$out/share/applications/io.github.GetTuh.RepackInstaller.desktop"
          substituteInPlace "$out/share/applications/io.github.GetTuh.RepackInstaller.desktop" \
            --replace-fail 'Exec=run.sh' 'Exec=repack-installer'
          install -Dm644 icon.png \
            "$out/share/icons/hicolor/256x256/apps/io.github.GetTuh.RepackInstaller.png"
          runHook postInstall
        '';

        preFixup = ''
          gappsWrapperArgs+=(
            --set REPACK_INSTALLER_UMU ${umu}
            --prefix PATH : ${pkgs.lib.makeBinPath [ pkgs.procps ]}
          )
        '';

        meta.mainProgram = "repack-installer";
      };

      checks.${system}.tests = pkgs.runCommand "repack-installer-tests" { } ''
        cp -r ${self} source
        cd source
        ${python}/bin/python3 -B -m unittest discover -v
        ${pkgs.lib.getExe self.packages.${system}.default} --help
        touch "$out"
      '';

      devShells.${system}.default = pkgs.mkShell {
        packages = [
          python
          pkgs.gobject-introspection
          pkgs.procps
          pkgs.umu-launcher
        ];
        buildInputs = gtkLibraries;
        REPACK_INSTALLER_UMU = umu;
      };
    };
}
