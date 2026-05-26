# Maintainer: Federico Yulita <federico_yulita@hotmail.com>
_pkgname="srt-edit"
pkgname="$_pkgname-git"
pkgver=1
pkgrel=1
pkgdesc="A simple tool to edit .srt subtitles from the command line"
arch=("any")
url="https://github.com/fyulita/$_pkgname"
license=("GPL-3.0-or-later")
depends=("python")
makedepends=("git")
provides=("$_pkgname")
conflicts=("$_pkgname")
source=("$_pkgname::git+$url.git")
md5sums=("SKIP")

pkgver() {
    cd "$srcdir/$_pkgname"
    printf "r%s.%s" "$(git rev-list --count HEAD)" "$(git rev-parse --short HEAD)"
}

package() {
    cd "$srcdir/$_pkgname"
    install -Dm755 srt_edit.py "$pkgdir/usr/bin/$_pkgname"
    install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
    install -Dm644 LICENSE.md "$pkgdir/usr/share/licenses/$pkgname/LICENSE.md"
}
