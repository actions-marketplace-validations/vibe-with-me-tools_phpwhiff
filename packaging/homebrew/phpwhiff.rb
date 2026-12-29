# For a tap such as OWNER/homebrew-tap. Fill in the three sums from SHA256SUMS of the release:
#   packaging/homebrew/fill.sh SHA256SUMS > phpwhiff.rb
class Phpwhiff < Formula
  desc "PHP_CodeSniffer rewritten in Blood: the bloody fast PHP sniffer"
  homepage "https://github.com/vibe-with-me-tools/phpwhiff"
  version "0.2.0"
  license all_of: ["BSD-3-Clause", "MIT", "LGPL-3.0-or-later"]

  on_macos do
    depends_on arch: :arm64
    url "https://github.com/vibe-with-me-tools/phpwhiff/releases/download/v#{version}/phpwhiff-macos-arm64.tar.gz"
    sha256 "SUM_macos-arm64"
  end

  on_linux do
    on_intel do
      url "https://github.com/vibe-with-me-tools/phpwhiff/releases/download/v#{version}/phpwhiff-linux-x64.tar.gz"
      sha256 "SUM_linux-x64"
    end
    on_arm do
      url "https://github.com/vibe-with-me-tools/phpwhiff/releases/download/v#{version}/phpwhiff-linux-arm64.tar.gz"
      sha256 "SUM_linux-arm64"
    end
  end

  def install
    bin.install "phpwhiff"
    doc.install "README.md", "LICENSE", "licenses"
  end

  test do
    (testpath/"a.php").write "<?php\n$a=1;\n"
    assert_match "PSR12.Operators.OperatorSpacing", shell_output("#{bin}/phpwhiff --standard=PSR12 -s a.php", 2)
  end
end
