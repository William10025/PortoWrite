// editor.js - TipTap 2 spike (UMD/CDN globals, no bundler)
const { Editor, Node } = window.TiptapCore;
const { StarterKit } = window.TiptapStarterKit;

const CustomParagraph = Node.create({
    name: 'paragraph',

    addAttributes() {
        return {
            styleName: { default: 'body' },
            dropCap:   { default: false }
        };
    },

    parseHTML() {
        return [{
            tag: 'p',
            getAttrs: (dom) => ({
                styleName: dom.className.match(/para-(\w+)/)?.[1] || 'body',
                dropCap: dom.classList.contains('para-dropcap')
            })
        }];
    },

    renderHTML({ node, HTMLAttributes }) {
        const classes = [`para-${node.attrs.styleName}`];
        if (node.attrs.dropCap) classes.push('para-dropcap');
        return ['p', { ...HTMLAttributes, class: classes.join(' ') }, 0];
    },

    addCommands() {
        return {
            setParagraphStyle: (styleName) => ({ commands }) =>
                commands.updateAttributes('paragraph', { styleName }),

            toggleDropCap: () => ({ commands, state }) => {
                const node = state.doc.nodeAt(state.selection.from);
                return commands.updateAttributes('paragraph', {
                    dropCap: !(node?.attrs?.dropCap)
                });
            }
        };
    }
});

let _debounceTimer = null;

const editor = new Editor({
    element: document.getElementById('editor'),
    extensions: [
        StarterKit.configure({ paragraph: false }),
        CustomParagraph
    ],
    content: `
        <p class="para-chapter">Chapter One</p>
        <p class="para-body">It was a dark and stormy night. The wind howled through the trees as rain lashed the windows.</p>
        <p class="para-body para-dropcap">A lone figure stood at the threshold, shadows pooling around his feet as lightning split the sky.</p>
    `,
    onUpdate: ({ editor }) => {
        clearTimeout(_debounceTimer);
        _debounceTimer = setTimeout(() => {
            window.pywebview?.api?.onContentChange(JSON.stringify(editor.getJSON()));
        }, 300);
    }
});

// --- Toolbar globals (called from index.html buttons) ---
function setStyle(name) {
    editor.chain().focus().setParagraphStyle(name).run();
}

function toggleDropCap() {
    editor.chain().focus().toggleDropCap().run();
}

function runStyleBench() {
    const status = document.getElementById('status');
    const paragraphs = Array.from({ length: 500 }, (_, i) =>
        `<p class="para-body">Paragraph ${i + 1}: The quick brown fox jumps over the lazy dog.</p>`
    ).join('');
    editor.commands.setContent(paragraphs);

    const count = editor.state.doc.childCount;
    const t0 = performance.now();

    // Single transaction: all setNodeMarkup calls, one dispatch
    const tr = editor.state.tr;
    editor.state.doc.descendants((node, pos) => {
        if (node.type.name === 'paragraph') {
            tr.setNodeMarkup(pos, undefined, { ...node.attrs, styleName: 'chapter' });
        }
    });
    editor.view.dispatch(tr);

    const elapsed = (performance.now() - t0).toFixed(1);
    status.textContent = `Style update: ${elapsed}ms (${count} paragraphs)`;
}

// --- Bridge surface exposed to Python via evaluate_js ---
window.editorGetJSON    = () => editor.getJSON();
window.editorSetContent = (json) => editor.commands.setContent(json);

console.log('TipTap editor initialized');
