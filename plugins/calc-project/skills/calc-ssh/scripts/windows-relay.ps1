param([string]$Target, [int]$Port)
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
using System;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;

public static class CalcRelay {
    static async Task Forward(TcpClient client, string target, int port) {
        using (client)
        using (var upstream = new TcpClient()) {
            try {
                await upstream.ConnectAsync(target, port);
                var a = client.GetStream();
                var b = upstream.GetStream();
                await await Task.WhenAny(a.CopyToAsync(b), b.CopyToAsync(a));
            } catch (Exception ex) {
                Console.Error.WriteLine("calc-ssh relay: " + ex.Message);
            }
        }
    }

    public static void Run(string target, int port) {
        var server = new TcpListener(IPAddress.Loopback, 22022);
        server.ExclusiveAddressUse = true;
        try { server.Start(); }
        catch (SocketException ex) {
            if (ex.SocketErrorCode != SocketError.AddressAlreadyInUse &&
                ex.SocketErrorCode != SocketError.AccessDenied) throw;
            server.Stop();
            server = new TcpListener(IPAddress.Loopback, 0);
            server.ExclusiveAddressUse = true;
            server.Start();
        }
        try {
            Console.WriteLine("READY " + ((IPEndPoint)server.LocalEndpoint).Port);
            Console.Out.Flush();
            // The WSL parent owns stdin. EOF also releases the port on parent exit.
            var stop = Task.Run(() => Console.ReadLine());
            while (true) {
                var accept = server.AcceptTcpClientAsync();
                if (Task.WaitAny(stop, accept) == 0) break;
                var forwarding = Forward(accept.Result, target, port);
            }
        } finally {
            server.Stop();
        }
    }
}
'@
[CalcRelay]::Run($Target, $Port)
