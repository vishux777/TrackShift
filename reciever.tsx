import dgram, { type RemoteInfo } from 'dgram';
import { SocketEvents, UdpEvents } from '../types/SocketEvents.ts';
import { handleStreamedData } from '../DataHandler/HandleData.ts';
import { relayServer } from '../index.ts';
import { socketServer } from '../socketServer/SocketServer.ts';

export class UdPServer  {
    public UdpSocket: dgram.Socket;
    private lastSeq = -1; // track ordering
    static instance: UdPServer | null;

    
    static getInstance() {
        if (!UdPServer.instance) {
            UdPServer.instance = new UdPServer();
        }
        return UdPServer.instance;
    }

    constructor() {
        this.UdpSocket = dgram.createSocket({ type: 'udp4', reuseAddr: true });

        this.UdpSocket.bind(
            {
                address: '0.0.0.0',
                port: 4443,
            },
            () => {
                console.log('Dgram socket binded to port 4443');
            }
        );

        this.dgramSocketHandler();
    }


    private sendAck(seq: number, rinfo: RemoteInfo) {
        const ack = Buffer.alloc(5);
        ack.writeUInt32BE(seq + 1, 0);
        ack.writeUInt8(1, 4);

        // Python is listening on 3001
        this.UdpSocket.send(ack, 3001, rinfo.address, (err) => {
            if (err) console.log("ACK send error:", err);
            else console.log(`ACK sent for seq ${seq}`);
        });
    }


    private dgramSocketHandler() {
        this.UdpSocket.on(
            UdpEvents.Message,
            (data: Buffer, rinfo: RemoteInfo) => {
                if (data.length < 5) {
                    console.log('Packet too small');
                    return;
                }
                const seq = data.readUInt32BE(0); //First 4 byte -> sequence number
                const flag = data.readUInt8(4); //Another 1 byte -> flag
                const payload = data.slice(5) //Data payload
                
                if (seq !== this.lastSeq + 1) {
                    console.warn(
                        `⚠️ Packet out of order: expected ${this.lastSeq + 1
                        } but got ${seq}`
                    );

                }
                this.sendAck(seq , rinfo)
                this.lastSeq = seq;

                handleStreamedData(payload)
                console.log(`📦 UDP Packet: 
    Seq:   ${seq}
    Flag:  ${flag}
    Data:  ${payload} 
    From:  ${rinfo.address}:${rinfo.port}
`);
            }
        );
    }
}