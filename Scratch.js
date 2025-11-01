class AudioLoudnessExtension {
    constructor() {
        this.loudnessValue = 0;
        this.isFetching = false;
    }

    getInfo() {
        return {
            id: 'audioLoudness',
            name: '音频响度',
            blocks: [
                {
                    opcode: 'getLoudness',
                    blockType: Scratch.BlockType.REPORTER,
                    text: '响度值'
                },
                {
                    opcode: 'isSoundLoud',
                    blockType: Scratch.BlockType.BOOLEAN,
                    text: '响度超过[THRESHOLD]?',
                    arguments: {
                        THRESHOLD: {
                            type: Scratch.ArgumentType.NUMBER,
                            defaultValue: 30
                        }
                    }
                }
            ]
        };
    }

    async getLoudness() {
        if (this.isFetching) return this.loudnessValue;

        this.isFetching = true;
        try {
            const response = await fetch('http://localhost:11451');
            if (response.ok) {
                const data = await response.json();
                this.loudnessValue = data.loudness;
            }
        } catch (error) {
            console.warn('无法获取响度数据:', error);
        } finally {
            this.isFetching = false;
        }

        return this.loudnessValue;
    }


    async isSoundLoud(args) {
        const value = await this.getLoudness();
        return value > args.THRESHOLD;
    }
}

Scratch.extensions.register(new AudioLoudnessExtension());