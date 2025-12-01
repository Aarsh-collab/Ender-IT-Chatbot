import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";


export default function TestShadcn() {
  return (
    <div className="p-10 space-y-4">
      <h1 className="text-3xl font-bold">Shadcn Test</h1>
      
      <Button>Test Button</Button>
      <Avatar>
        <AvatarFallback>AS</AvatarFallback>
      </Avatar>
    </div>
  );
}