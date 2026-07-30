'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function Navbar() {
  const pathname = usePathname();

  return (
    <nav className="navbar">
      <Link href="/" className="navbar-brand">
        <span>ResearchLens</span>
      </Link>
      <ul className="navbar-nav">
        <li>
          <Link
            href="/"
            className={pathname === '/' ? 'active' : ''}
          >
            Upload
          </Link>
        </li>
        <li>
          <Link
            href="/library"
            className={pathname === '/library' ? 'active' : ''}
          >
            Library
          </Link>
        </li>
      </ul>
    </nav>
  );
}
