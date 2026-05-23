"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth-context";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";

export function Navbar() {
  const { user, logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <nav className="border-b bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo/Brand */}
          <div className="flex items-center">
            <Link href="/dashboard" className="text-2xl font-bold text-gray-900">
              AgentIQ
            </Link>
          </div>

          {/* Navigation Links */}
          <div className="hidden md:flex items-center space-x-8">
            <Link
              href="/dashboard"
              className="text-gray-700 hover:text-gray-900 px-3 py-2 text-sm font-medium"
            >
              Dashboard
            </Link>
            <Link
              href="/research"
              className="text-gray-700 hover:text-gray-900 px-3 py-2 text-sm font-medium"
            >
              Research
            </Link>
            <Link
              href="/history"
              className="text-gray-700 hover:text-gray-900 px-3 py-2 text-sm font-medium"
            >
              History
            </Link>
          </div>

          {/* User Section */}
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-700">{user?.email}</span>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              Logout
            </Button>
          </div>
        </div>

        {/* Mobile Navigation */}
        <div className="md:hidden pb-3 space-y-1">
          <Link
            href="/dashboard"
            className="block text-gray-700 hover:bg-gray-100 px-3 py-2 rounded-md text-sm font-medium"
          >
            Dashboard
          </Link>
          <Link
            href="/research"
            className="block text-gray-700 hover:bg-gray-100 px-3 py-2 rounded-md text-sm font-medium"
          >
            Research
          </Link>
          <Link
            href="/history"
            className="block text-gray-700 hover:bg-gray-100 px-3 py-2 rounded-md text-sm font-medium"
          >
            History
          </Link>
        </div>
      </div>
    </nav>
  );
}
