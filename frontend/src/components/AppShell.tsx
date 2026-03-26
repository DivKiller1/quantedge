import { ReactNode } from "react";
import Sidebar from "./Sidebar";

export default function AppShell({ children }: { children: ReactNode }) {
    return (
        <div className="min-h-screen flex">
            <Sidebar />
            <main
                className="flex-1 ml-[220px] min-h-screen overflow-y-auto"
                style={{ background: "linear-gradient(160deg, #0b0f1a 0%, #111827 100%)" }}
            >
                {children}
            </main>
        </div>
    );
}
