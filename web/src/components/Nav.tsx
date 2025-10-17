"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useSession, signOut } from "next-auth/react";

function NavLink({ href, label }: { href: string; label: string }) {
  const pathname = usePathname();
  const active = pathname === href;
  return (
    <Link
      className={`px-3 py-2 rounded ${active ? "bg-gray-200 dark:bg-gray-800" : "hover:bg-gray-100 dark:hover:bg-gray-900"}`}
      href={href}
    >
      {label}
    </Link>
  );
}

export default function Nav() {
  const { status } = useSession();

  return (
    <header className="border-b">
      <div className="max-w-5xl mx-auto flex items-center justify-between p-4">
        <Link href="/" className="font-semibold">
          Book Club
        </Link>
        <nav className="flex items-center gap-2">
          {status === "authenticated" ? (
            <>
              <NavLink href="/books" label="Books" />
              <NavLink href="/reading-list" label="Reading List" />
              <button
                onClick={() => signOut({ callbackUrl: "/" })}
                className="px-3 py-2 rounded bg-red-500 text-white hover:bg-red-600"
              >
                Sign out
              </button>
            </>
          ) : (
            <>
              <NavLink href="/login" label="Login" />
              <NavLink href="/register" label="Register" />
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
