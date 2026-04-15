import asyncio
import websockets
import json

async def test_mouth():
    uri = "ws://localhost:8001"
    websocket = await websockets.connect(uri)
    
    # Authenticate first
    auth_request = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "auth1",
        "messageType": "AuthenticationTokenRequest",
        "data": {
            "pluginName": "MinamiAI",
            "pluginDeveloper": "Akaban",
            "pluginIcon": None
        }
    }
    await websocket.send(json.dumps(auth_request))
    response = json.loads(await websocket.recv())
    token = response["data"]["authenticationToken"]
    
    authenticate = {
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "auth2",
        "messageType": "AuthenticationRequest",
        "data": {
            "pluginName": "MinamiAI",
            "pluginDeveloper": "Akaban",
            "authenticationToken": token
        }
    }
    await websocket.send(json.dumps(authenticate))
    await websocket.recv()
    
    # Now slam the mouth open and hold it for 3 seconds
    print("Opening mouth now...")
    for i in range(30):
        request = {
            "apiName": "VTubeStudioPublicAPI",
            "apiVersion": "1.0",
            "requestID": "mouth1",
            "messageType": "InjectParameterDataRequest",
            "data": {
                "faceFound": False,
                "mode": "set",
                "parameterValues": [
                    {
                        "id": "MouthOpen",
                        "value": 1.0
                    }
                ]
            }
        }
        await websocket.send(json.dumps(request))
        response = json.loads(await websocket.recv())
        print(f"Response: {response}")
        await asyncio.sleep(0.1)
    
    print("Done")
    await websocket.close()

asyncio.run(test_mouth())